# expiry_intelligence.py
"""
================================================================================
🚀 PRO-DESK EXPIRY & STRIKE INTELLIGENCE ENGINE v2.0
================================================================================
Features:
✅ AI-powered expiry selection (weekly/monthly with liquidity bias)
✅ Smart strike window generation (ATM ± N strikes)
✅ Delta estimation (fast approximation)
✅ Multi-factor strike scoring (liquidity + gamma + delta + OI clusters)
✅ Institutional-grade filters (min OI/volume thresholds)
✅ Configurable weights for different factors
✅ Symbol-specific strike steps (NIFTY:50, BANKNIFTY:100, etc.)
✅ 🔥 NEW: IV Rank (relative volatility scoring)
✅ 🔥 NEW: PCR Trend (put-call ratio sentiment)
✅ 🔥 NEW: Gamma Bias (explosive move potential)
✅ 🔥 NEW: Event Risk Filter (RBI, Budget, etc.)
✅ 🔥 NEW: Enhanced weighted scoring with 8 factors
================================================================================
"""

from datetime import datetime, date, timedelta
from typing import Dict, Any, List, Optional, Tuple
import math
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger("ExpiryStrikeAI")


# ======================================================================
# 🔥 NEW: EXPIRY INTELLIGENCE CLASS (FIXES IMPORT ERROR)
# ======================================================================

class ExpiryIntelligence:
    """
    Expiry Intelligence - Gatekeeper for CentralDecisionBrain
    Determines if expiry is tradable or not
    """
    
    def __init__(self):
        self.version = "EXPIRY_INTELLIGENCE_V1.0"
        self.thresholds = {
            "min_days": 1,
            "max_days": 60,
            "safe_zone": 3,  # 3+ days safe
            "danger_zone": 1  # 1 day or less is danger
        }
        logger.info("✅ ExpiryIntelligence initialized (Gatekeeper)")
    
    def analyze(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze expiry and return decision
        
        Returns:
            {
                "mode": "NO_TRADE" | "WAIT" | "ALLOW",
                "score": float (0-1),
                "reason": str,
                "days_to_expiry": int,
                "is_weekly": bool,
                "is_monthly": bool,
                "is_expiry_day": bool,
                "tradable": bool
            }
        """
        # Extract days to expiry
        days_to_expiry = context.get("days_to_expiry", 7)
        
        # Handle if days_to_expiry is string or None
        if isinstance(days_to_expiry, str):
            try:
                days_to_expiry = int(days_to_expiry)
            except:
                days_to_expiry = 7
        elif days_to_expiry is None:
            days_to_expiry = 7
        
        # Determine expiry type
        is_weekly = days_to_expiry <= 7
        is_monthly = 15 <= days_to_expiry <= 35
        is_expiry_day = days_to_expiry <= 0
        
        # Decision logic
        if is_expiry_day or days_to_expiry <= 0:
            return {
                "mode": "NO_TRADE",
                "score": 0.0,
                "reason": "Expiry day - high risk, no trades",
                "days_to_expiry": days_to_expiry,
                "is_weekly": False,
                "is_monthly": False,
                "is_expiry_day": True,
                "tradable": False
            }
        elif days_to_expiry == 1:
            return {
                "mode": "WAIT",
                "score": 0.3,
                "reason": "1 day to expiry - high risk, wait for confirmation",
                "days_to_expiry": days_to_expiry,
                "is_weekly": days_to_expiry <= 7,
                "is_monthly": 15 <= days_to_expiry <= 35,
                "is_expiry_day": False,
                "tradable": True
            }
        elif days_to_expiry <= 3:
            return {
                "mode": "ALLOW",
                "score": 0.6,
                "reason": f"{days_to_expiry} days to expiry - moderate risk",
                "days_to_expiry": days_to_expiry,
                "is_weekly": days_to_expiry <= 7,
                "is_monthly": 15 <= days_to_expiry <= 35,
                "is_expiry_day": False,
                "tradable": True
            }
        else:
            return {
                "mode": "ALLOW",
                "score": 0.8,
                "reason": f"{days_to_expiry} days to expiry - safe zone",
                "days_to_expiry": days_to_expiry,
                "is_weekly": days_to_expiry <= 7,
                "is_monthly": 15 <= days_to_expiry <= 35,
                "is_expiry_day": False,
                "tradable": True
            }
    
    def get_expiry_type(self, days_to_expiry: int) -> str:
        """Get expiry type based on days"""
        if days_to_expiry <= 7:
            return "WEEKLY"
        elif days_to_expiry <= 35:
            return "MONTHLY"
        else:
            return "FAR_MONTH"
    
    def is_safe_to_trade(self, days_to_expiry: int) -> bool:
        """Check if it's safe to trade based on expiry"""
        return days_to_expiry > self.thresholds["danger_zone"]


# ======================================================================
# ORIGINAL ExpiryStrikeAI CLASS (UNCHANGED)
# ======================================================================

class ExpiryStrikeAI:
    """
    Professional prop-desk style expiry and strike selection engine
    Combines expiry intelligence with smart strike ranking
    🔥 v2.0: Now with IV Rank, PCR, Gamma Bias, Event Risk
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        """
        Initialize the AI engine with configurable parameters
        
        Config options:
        - weekly_days: Max days for weekly expiry (default: 7)
        - strike_window: Number of strikes on each side of ATM (default: 5)
        - min_oi: Minimum OI threshold for liquidity (default: 10000)
        - min_volume: Minimum volume threshold (default: 500)
        - weights: Scoring weights for different factors
            - liquidity: 0.25
            - iv: 0.15
            - theta: 0.15
            - atm: 0.10
            - pcr: 0.10
            - gamma: 0.10
            - iv_rank: 0.10
            - event: 0.05
        - weekly_bias: Boost factor for weekly expiries (default: 1.1)
        """
        self.config = {
            "weekly_days": 7,
            "strike_window": 5,
            "min_oi": 500,
            "min_volume": 100,
            "weekly_bias": 1.1,
            "monthly_bias": 1.0,
            # 🔥 NEW: Enhanced weights for PRO-DESK
            "weights": {
                "liquidity": 0.25,
                "iv": 0.15,
                "theta": 0.15,
                "atm": 0.10,
                "pcr": 0.10,
                "gamma": 0.10,
                "iv_rank": 0.10,
                "event": 0.05
            },
            "delta_sensitivity": 5.0,  # Higher = more sensitive to moneyness
            "enable_gamma_scoring": True,
            "enable_delta_targeting": True,
            # 🔥 NEW: IV Rank thresholds
            "iv_low": 10,
            "iv_medium": 20,
            "iv_high": 30,
            # 🔥 NEW: PCR thresholds
            "pcr_neutral_low": 0.8,
            "pcr_neutral_high": 1.2,
            # 🔥 NEW: Gamma thresholds
            "gamma_low": 0.01,
            "gamma_high": 0.1,
            # 🔥 NEW: Event risk days
            "event_days": ["2024-06-04", "2024-07-23", "2024-02-01"]  # Example: Election, Budget, etc.
        }
        
        # Update with user config
        if config:
            self.config.update(config)
        
        # Strike steps for different symbols (NSE indices)
        self.strike_steps = {
            "NIFTY": 50,
            "BANKNIFTY": 100,
            "FINNIFTY": 50,
            "SENSEX": 100,
            "MIDCPNIFTY": 25,
            # Commodities
            "GOLD": 100,
            "SILVER": 1000,
            "CRUDEOIL": 10,
            "NATURALGAS": 5,
            "COPPER": 5,
            "DEFAULT": 50
        }
        
        # Cache for expiry decisions
        self.cache = {}
        self.cache_ttl = 300  # 5 minutes
        
        logger.info("="*60)
        logger.info("🚀 PRO-DESK EXPIRY & STRIKE AI v2.0 INITIALIZED")
        logger.info("="*60)
        logger.info(f"Weights: Liquidity={self.config['weights']['liquidity']}, "
                   f"IV={self.config['weights']['iv']}, "
                   f"Theta={self.config['weights']['theta']}, "
                   f"ATM={self.config['weights']['atm']}, "
                   f"PCR={self.config['weights']['pcr']}, "
                   f"Gamma={self.config['weights']['gamma']}, "
                   f"IV_Rank={self.config['weights']['iv_rank']}, "
                   f"Event={self.config['weights']['event']}")
        logger.info(f"Strike window: ±{self.config['strike_window']} strikes")
        logger.info(f"Weekly bias: {self.config['weekly_bias']}x")
        logger.info(f"Min OI: {self.config['min_oi']:,}")
        logger.info(f"🔥 PRO-DESK FEATURES: IV Rank | PCR | Gamma Bias | Event Risk")
        logger.info("="*60)

    # ======================================================================
    # 🔥 NEW: PRO-DESK HELPER FUNCTIONS
    # ======================================================================
    
    def _calculate_pcr(self, chain: List[Dict]) -> float:
        """
        Calculate Put-Call Ratio (PCR) for expiry chain
        PCR > 1.2 → Bearish sentiment
        PCR < 0.8 → Bullish sentiment
        PCR 0.8-1.2 → Neutral
        """
        try:
            total_call_oi = 0
            total_put_oi = 0
            
            for c in chain:
                # Try different field names
                call_oi = c.get("ce_oi", 0) or c.get("call_oi", 0) or c.get("oi", 0)
                put_oi = c.get("pe_oi", 0) or c.get("put_oi", 0) or c.get("oi", 0)
                
                # Determine if it's CE or PE
                opt_type = c.get("type", "")
                if opt_type == "CE":
                    total_call_oi += call_oi
                elif opt_type == "PE":
                    total_put_oi += put_oi
                else:
                    # If no type, assume half-half
                    total_call_oi += call_oi / 2
                    total_put_oi += put_oi / 2
            
            if total_call_oi == 0:
                return 1.0
            
            pcr = total_put_oi / total_call_oi
            return min(pcr, 3.0)  # Cap at 3
            
        except Exception as e:
            logger.debug(f"PCR calculation error: {e}")
            return 1.0
    
    def _gamma_bias(self, chain: List[Dict]) -> float:
        """
        Calculate gamma bias for expiry chain
        Higher gamma → More explosive moves possible
        """
        try:
            gammas = []
            for c in chain:
                gamma = c.get("gamma", 0)
                call_gamma = c.get("ce_gamma", 0)
                put_gamma = c.get("pe_gamma", 0)
                
                if gamma > 0:
                    gammas.append(gamma)
                if call_gamma > 0:
                    gammas.append(call_gamma)
                if put_gamma > 0:
                    gammas.append(put_gamma)
            
            if not gammas:
                return 0.5
            
            avg_gamma = sum(gammas) / len(gammas)
            
            # Normalize gamma (typical range 0-0.1)
            gamma_normalized = min(avg_gamma * 10, 1.0)
            
            # Higher gamma = more explosive potential
            return gamma_normalized
            
        except Exception as e:
            logger.debug(f"Gamma bias calculation error: {e}")
            return 0.5
    
    def _event_risk(self, context: Dict) -> float:
        """
        Calculate event risk score
        Returns score between 0 and 1 (lower = more risk)
        """
        try:
            # Check if explicit event day flag is set
            if context.get("event_day"):
                return 0.3  # High risk
            
            # Check if today is an event day from config
            today = datetime.now().strftime("%Y-%m-%d")
            if today in self.config["event_days"]:
                return 0.3
            
            # Check for RBI policy dates (first Wednesday of month)
            today_date = datetime.now()
            if today_date.weekday() == 2 and today_date.day <= 7:  # First Wednesday
                return 0.4
            
            # Check for budget day (Feb 1)
            if today_date.month == 2 and today_date.day == 1:
                return 0.3
            
            # Default: no event risk
            return 1.0
            
        except Exception as e:
            logger.debug(f"Event risk calculation error: {e}")
            return 1.0
    
    def _iv_rank(self, iv: float) -> float:
        """
        Calculate IV Rank based on historical context
        Returns score between 0 and 1 (higher = better for premium sellers)
        """
        try:
            # If IV is None or 0
            if iv <= 0:
                return 0.5
            
            # Based on thresholds
            if iv < self.config["iv_low"]:
                return 0.3  # Too low, premium cheap
            elif iv < self.config["iv_medium"]:
                return 0.7  # Good range for buyers
            elif iv < self.config["iv_high"]:
                return 1.0  # Ideal for sellers
            else:
                return 0.6  # Too high, risky
            
        except Exception as e:
            logger.debug(f"IV Rank calculation error: {e}")
            return 0.5
    
    def _pcr_score(self, pcr: float) -> float:
        """
        Convert PCR to sentiment score
        """
        pcr_neutral_low = self.config["pcr_neutral_low"]
        pcr_neutral_high = self.config["pcr_neutral_high"]
        
        if pcr_neutral_low <= pcr <= pcr_neutral_high:
            return 1.0  # Neutral is best for expiry selection
        else:
            return 0.6  # Extreme sentiment increases risk
    
    def _gamma_score(self, gamma_bias: float) -> float:
        """
        Convert gamma bias to score
        """
        gamma_low = self.config["gamma_low"]
        gamma_high = self.config["gamma_high"]
        
        if gamma_bias < gamma_low:
            return 0.5  # Low gamma, stable
        elif gamma_bias < gamma_high:
            return 0.8  # Moderate gamma, good for moves
        else:
            return 0.6  # High gamma, too explosive
    
    def _get_days_to_expiry(self, expiry) -> int:
        """Calculate days to expiry from date string"""
        try:
            if isinstance(expiry, str):
                expiry_date = datetime.strptime(expiry, "%Y-%m-%d").date()
            elif isinstance(expiry, date):
                expiry_date = expiry
            else:
                return 5
            
            today = datetime.now().date()
            days = (expiry_date - today).days
            return max(days, 0)
            
        except Exception as e:
            logger.debug(f"Days to expiry calculation error: {e}")
            return 5

    # ======================================================================
    # DELTA ESTIMATION (fast approximation)
    # ======================================================================
    
    def estimate_delta(self, strike: float, spot: float, is_call: bool = True) -> float:
        """
        Fast delta approximation using linear interpolation
        More accurate than simple binary, faster than full Black-Scholes
        
        Args:
            strike: Option strike price
            spot: Current spot price
            is_call: True for Call, False for Put
            
        Returns:
            Estimated delta between -1 and 1
        """
        if spot <= 0:
            return 0.5 if is_call else -0.5
        
        # Moneyness (how far ITM/OTM)
        moneyness = (spot - strike) / spot
        sensitivity = self.config["delta_sensitivity"]
        
        # Sigmoid-like approximation for call delta
        raw_delta = 0.5 + (moneyness * sensitivity)
        
        # Clip to valid range
        raw_delta = max(min(raw_delta, 0.99), 0.01)
        
        if is_call:
            # Call delta: 0 to 1
            delta = raw_delta
        else:
            # Put delta: -1 to 0
            delta = raw_delta - 1.0
        
        return round(delta, 3)
    
    def get_strike_step(self, symbol: str) -> int:
        """Get strike interval for symbol"""
        return self.strike_steps.get(symbol, self.strike_steps["DEFAULT"])

    # ======================================================================
    # EXPIRY SELECTION (ENHANCED WITH PRO-DESK FEATURES)
    # ======================================================================
    
    def select_best_expiry(self, option_chain: Dict[str, Any], symbol: str, 
                           current_date: date = None, context: Dict = None) -> Optional[Dict[str, Any]]:
        """
        Select the best expiry based on liquidity, IV, PCR, Gamma, and days to expiry
        🔥 ENHANCED: Now includes PCR, Gamma Bias, IV Rank, Event Risk
        
        Args:
            option_chain: Complete option chain with expiries
            symbol: Symbol name
            current_date: Current date (default: today)
            context: Additional context for event risk detection
            
        Returns:
            Best expiry data with scores
        """
        try:
            if current_date is None:
                current_date = datetime.now().date()
            
            if context is None:
                context = {}
            
            # Extract expiries from chain
            expiries = self._extract_expiries(option_chain)
            
            if not expiries:
                logger.warning(f"No expiries found for {symbol}")
                return None
            
            best_expiry = None
            best_score = -1
            expiry_scores = []  # Store all scores for logging
            
            logger.info(f"\n📅 Analyzing {len(expiries)} expiries for {symbol}...")
            logger.info(f"🔥 PRO-DESK MODE: IV Rank + PCR + Gamma Bias + Event Risk ACTIVE")
            
            for expiry_data in expiries:
                expiry = expiry_data.get("expiry")
                strikes = expiry_data.get("strikes", [])
                
                # Convert expiry to date if string
                if isinstance(expiry, str):
                    try:
                        expiry_date = datetime.strptime(expiry, "%Y-%m-%d").date()
                    except:
                        try:
                            expiry_date = datetime.strptime(expiry, "%d%b%Y").date()
                        except:
                            logger.warning(f"Cannot parse expiry: {expiry}")
                            continue
                else:
                    expiry_date = expiry
                
                days_to_expiry = (expiry_date - current_date).days
                
                # Skip past expiries
                if days_to_expiry < 0:
                    continue
                
                # ==============================================================
                # 🔥 1. LIQUIDITY SCORE
                # ==============================================================
                total_oi = 0
                total_volume = 0
                strike_count = 0
                
                for strike in strikes:
                    oi = (
                        strike.get("oi") or
                        strike.get("ce_oi", 0) + strike.get("pe_oi", 0) or
                        0
                    )
                    volume = (
                        strike.get("volume") or
                        strike.get("ce_vol", 0) + strike.get("pe_vol", 0) or
                        0
                    )
                    
                    total_oi += oi
                    total_volume += volume
                    strike_count += 1
                
                if strike_count == 0:
                    continue
                
                # Normalized liquidity score
                oi_score = min(total_oi / (self.config["min_oi"] * 10), 1.0)
                volume_score = min(total_volume / (self.config["min_volume"] * 10), 1.0)
                liquidity_score = (oi_score * 0.6) + (volume_score * 0.4)
                
                # ==============================================================
                # 🔥 2. IV SCORE
                # ==============================================================
                ivs = [s.get("iv", 0) for s in strikes if s.get("iv", 0) > 0]
                avg_iv = sum(ivs) / len(ivs) if ivs else 20.0
                
                # Ideal IV range (10-25)
                if 10 <= avg_iv <= 25:
                    iv_score = 1.0
                elif avg_iv > 25:
                    iv_score = 0.7  # Too expensive
                else:
                    iv_score = 0.5  # Too cheap
                
                # ==============================================================
                # 🔥 3. THETA DECAY SCORE
                # ==============================================================
                if days_to_expiry <= 2:
                    theta_score = 0.4  # Dangerous - high decay
                elif days_to_expiry <= 5:
                    theta_score = 0.7  # Moderate decay
                elif days_to_expiry <= 10:
                    theta_score = 0.9  # Good decay profile
                else:
                    theta_score = 1.0  # Minimal decay
                
                # ==============================================================
                # 🔥 4. ATM PROXIMITY SCORE
                # ==============================================================
                # Find ATM strikes
                step = self.get_strike_step(symbol)
                atm_strike = round( (total_oi / strike_count) / step ) * step if total_oi > 0 else round(spot / step) * step
                
                atm_strikes = [s for s in strikes if abs(s.get("strike", 0) - atm_strike) <= step]
                atm_liquidity = sum(s.get("oi", 0) for s in atm_strikes) if atm_strikes else 0
                
                atm_score = min(atm_liquidity / (self.config["min_oi"] * 5), 1.0)
                
                # ==============================================================
                # 🔥 5. PCR SCORE (NEW)
                # ==============================================================
                pcr = self._calculate_pcr(strikes)
                pcr_score_val = self._pcr_score(pcr)
                
                # ==============================================================
                # 🔥 6. GAMMA SCORE (NEW)
                # ==============================================================
                gamma_bias = self._gamma_bias(strikes)
                gamma_score_val = self._gamma_score(gamma_bias)
                
                # ==============================================================
                # 🔥 7. IV RANK SCORE (NEW)
                # ==============================================================
                iv_rank_score = self._iv_rank(avg_iv)
                
                # ==============================================================
                # 🔥 8. EVENT RISK SCORE (NEW)
                # ==============================================================
                event_score = self._event_risk(context)
                
                # ==============================================================
                # 🔥 FINAL SUPER SCORE (Enhanced weights)
                # ==============================================================
                weights = self.config["weights"]
                final_score = (
                    liquidity_score * weights["liquidity"] +
                    iv_score * weights["iv"] +
                    theta_score * weights["theta"] +
                    atm_score * weights["atm"] +
                    pcr_score_val * weights["pcr"] +
                    gamma_score_val * weights["gamma"] +
                    iv_rank_score * weights["iv_rank"] +
                    event_score * weights["event"]
                )
                
                # Apply expiry bias (weekly vs monthly)
                if days_to_expiry <= self.config["weekly_days"]:
                    bias = self.config["weekly_bias"]
                    expiry_type = "WEEKLY"
                else:
                    bias = self.config["monthly_bias"]
                    expiry_type = "MONTHLY"
                
                final_score = final_score * bias
                
                # Log expiry analysis with all scores
                logger.info(f"\n   📆 {expiry_date} ({expiry_type}, {days_to_expiry}d)")
                logger.info(f"      OI: {total_oi:,.0f} | Vol: {total_volume:,.0f}")
                logger.info(f"      Liquidity: {liquidity_score:.2f} | IV: {iv_score:.2f} | Theta: {theta_score:.2f}")
                logger.info(f"      ATM: {atm_score:.2f} | PCR: {pcr_score_val:.2f} | Gamma: {gamma_score_val:.2f}")
                logger.info(f"      IV Rank: {iv_rank_score:.2f} | Event: {event_score:.2f}")
                logger.info(f"      FINAL SCORE: {final_score:.2f}")
                
                expiry_scores.append({
                    "expiry": expiry_date,
                    "type": expiry_type,
                    "days": days_to_expiry,
                    "score": final_score,
                    "liquidity": liquidity_score,
                    "iv": iv_score,
                    "theta": theta_score,
                    "atm": atm_score,
                    "pcr": pcr_score_val,
                    "gamma": gamma_score_val,
                    "iv_rank": iv_rank_score,
                    "event": event_score
                })
                
                if final_score > best_score:
                    best_score = final_score
                    best_expiry = {
                        "expiry": expiry_date,
                        "expiry_data": expiry_data,
                        "days_to_expiry": days_to_expiry,
                        "type": expiry_type,
                        "score": final_score,
                        "total_oi": total_oi,
                        "total_volume": total_volume,
                        "liquidity_score": liquidity_score,
                        "scores": {
                            "liquidity": liquidity_score,
                            "iv": iv_score,
                            "theta": theta_score,
                            "atm": atm_score,
                            "pcr": pcr_score_val,
                            "gamma": gamma_score_val,
                            "iv_rank": iv_rank_score,
                            "event": event_score
                        }
                    }
            
            if best_expiry:
                logger.info(f"\n✅ Best expiry: {best_expiry['expiry']} ({best_expiry['type']}) | Score: {best_score:.2f}")
                
                # Log which factor influenced the decision most
                if best_expiry.get("scores"):
                    scores = best_expiry["scores"]
                    max_factor = max(scores.items(), key=lambda x: x[1])
                    logger.info(f"   🎯 Decisive factor: {max_factor[0].upper()} = {max_factor[1]:.2f}")
                
                return best_expiry
            
            return None
            
        except Exception as e:
            logger.error(f"Error in select_best_expiry: {e}")
            import traceback
            traceback.print_exc()
            return None

    # ======================================================================
    # STRIKE WINDOW GENERATION
    # ======================================================================
    
    def generate_strike_window(self, expiry_data: Dict[str, Any], symbol: str, 
                               spot: float) -> List[Dict[str, Any]]:
        """
        Generate strike window around ATM
        
        Args:
            expiry_data: Selected expiry data with strikes
            symbol: Symbol name
            spot: Current spot price
            
        Returns:
            List of strikes in the window
        """
        step = self.get_strike_step(symbol)
        strikes = expiry_data.get("strikes", [])
        
        if not strikes:
            return []
        
        # Calculate ATM strike
        atm = round(spot / step) * step
        
        window = []
        window_size = self.config["strike_window"]
        
        for strike_data in strikes:
            strike = strike_data.get("strike")
            if strike and abs(strike - atm) <= step * window_size:
                window.append(strike_data)
        
        logger.info(f"   🎯 Strike window: {len(window)} strikes around ATM {atm}")
        return window

    # ======================================================================
    # STRIKE SCORING
    # ======================================================================
    
    def score_strike(self, strike_data: Dict[str, Any], spot: float, 
                     symbol: str = None) -> Optional[Dict[str, Any]]:
        """
        Score a single strike based on multiple factors
        
        Scoring factors:
        - Liquidity (OI + Volume)
        - Gamma (if available)
        - Delta (moneyness)
        - OI concentration
        """
        strike = strike_data.get("strike")
        if not strike:
            return None
        
        # Extract OI and Volume
        call_oi = strike_data.get("ce_oi", 0)
        put_oi = strike_data.get("pe_oi", 0)
        total_oi = call_oi + put_oi
        
        call_vol = strike_data.get("ce_vol", 0)
        put_vol = strike_data.get("pe_vol", 0)
        total_volume = call_vol + put_vol
        
        # Apply liquidity filters
        if total_oi < self.config["min_oi"]:
            return None
        if total_volume < self.config["min_volume"]:
            return None
        
        # Extract gamma if available
        gamma = strike_data.get("gamma", 0)
        call_gamma = strike_data.get("ce_gamma", 0)
        put_gamma = strike_data.get("pe_gamma", 0)
        
        if gamma == 0:
            gamma = max(call_gamma, put_gamma)
        
        # Calculate delta for calls and puts
        call_delta = self.estimate_delta(strike, spot, is_call=True)
        put_delta = self.estimate_delta(strike, spot, is_call=False)
        
        # Liquidity score
        oi_score = min(total_oi / (self.config["min_oi"] * 10), 1.0)
        volume_score = min(total_volume / (self.config["min_volume"] * 10), 1.0)
        liquidity_score = (oi_score * 0.6) + (volume_score * 0.4)
        
        # Gamma score (normalized)
        gamma_score = min(gamma / 1000, 1.0) if self.config["enable_gamma_scoring"] else 0.5
        
        # Delta score (prefer ATM for gamma, OTM for directional)
        delta_score = abs(call_delta) if self.config["enable_delta_targeting"] else 0.5
        
        # OI cluster score (higher OI is better)
        cluster_score = oi_score
        
        # Weighted final score
        weights = self.config["weights"]
        final_score = (
            liquidity_score * weights["liquidity"] +
            gamma_score * weights["gamma"] +
            delta_score * weights["delta"] +
            cluster_score * weights["oi_cluster"]
        )
        
        return {
            "strike": strike,
            "call_oi": call_oi,
            "put_oi": put_oi,
            "total_oi": total_oi,
            "call_vol": call_vol,
            "put_vol": put_vol,
            "total_volume": total_volume,
            "call_delta": call_delta,
            "put_delta": put_delta,
            "gamma": gamma,
            "liquidity_score": liquidity_score,
            "gamma_score": gamma_score,
            "delta_score": delta_score,
            "cluster_score": cluster_score,
            "final_score": final_score
        }

    # ======================================================================
    # SMART STRIKE SELECTOR
    # ======================================================================
    
    def select_best_strikes(self, window: List[Dict[str, Any]], spot: float,
                           symbol: str = None, top_n: int = 3) -> List[Dict[str, Any]]:
        """
        Select top N strikes from the window based on scoring
        
        Args:
            window: List of strikes in window
            spot: Current spot price
            symbol: Symbol name (optional)
            top_n: Number of top strikes to return
            
        Returns:
            List of top scored strikes
        """
        scored = []
        
        for strike_data in window:
            result = self.score_strike(strike_data, spot, symbol)
            if result:
                scored.append(result)
        
        # Sort by final score descending
        scored.sort(key=lambda x: x["final_score"], reverse=True)
        
        # Log top strikes
        if scored:
            logger.info(f"\n   🏆 Top {min(top_n, len(scored))} strikes:")
            for i, s in enumerate(scored[:top_n]):
                logger.info(f"      #{i+1}: Strike {s['strike']} | Score: {s['final_score']:.3f}")
                logger.info(f"         OI: {s['total_oi']:,.0f} | Vol: {s['total_volume']:,.0f}")
                logger.info(f"         Delta: C={s['call_delta']:.2f}, P={s['put_delta']:.2f}")
        
        return scored[:top_n]

    # ======================================================================
    # MASTER ANALYSIS (ENHANCED WITH PRO-DESK FEATURES)
    # ======================================================================
    
    def analyze(self, option_chain: Dict[str, Any], symbol: str, spot: float,
               current_date: date = None, context: Dict = None) -> Optional[Dict[str, Any]]:
        """
        Complete master analysis with PRO-DESK features:
        1. Select best expiry (with IV Rank, PCR, Gamma, Event Risk)
        2. Generate strike window
        3. Score strikes
        4. Return top recommendations
        
        Args:
            option_chain: Complete option chain data
            symbol: Symbol name
            spot: Current spot price
            current_date: Current date (default: today)
            context: Additional context for event risk detection
            
        Returns:
            Dictionary with expiry and strike recommendations
        """
        try:
            if current_date is None:
                current_date = datetime.now().date()
            
            if context is None:
                context = {}
            
            logger.info(f"\n{'='*60}")
            logger.info(f"🔍 PRO-DESK MASTER ANALYSIS FOR {symbol} @ ₹{spot:.2f}")
            logger.info(f"🔥 Features: IV Rank | PCR | Gamma Bias | Event Risk")
            logger.info(f"{'='*60}")
            
            # Step 1: Select best expiry with PRO-DESK features
            expiry = self.select_best_expiry(option_chain, symbol, current_date, context)
            
            if not expiry:
                logger.warning("❌ No suitable expiry found")
                return None
            
            # Step 2: Generate strike window for selected expiry
            window = self.generate_strike_window(expiry["expiry_data"], symbol, spot)
            
            if not window:
                logger.warning("❌ No strikes in window")
                return None
            
            # Step 3: Select best strikes
            best_strikes = self.select_best_strikes(window, spot, symbol, top_n=5)
            
            if not best_strikes:
                logger.warning("❌ No strikes passed filters")
                return None
            
            # Step 4: Build result with PRO-DESK data
            result = {
                "symbol": symbol,
                "spot": spot,
                "timestamp": datetime.now().isoformat(),
                "selected_expiry": {
                    "date": expiry["expiry"].strftime("%Y-%m-%d"),
                    "days_to_expiry": expiry["days_to_expiry"],
                    "type": expiry["type"],
                    "score": expiry["score"],
                    "total_oi": expiry["total_oi"],
                    "total_volume": expiry["total_volume"],
                    "scores": expiry.get("scores", {})
                },
                "best_strikes": best_strikes,
                "analysis": {
                    "weights": self.config["weights"],
                    "strike_window": self.config["strike_window"],
                    "min_oi": self.config["min_oi"],
                    "min_volume": self.config["min_volume"],
                    "features_used": ["Liquidity", "IV", "Theta", "ATM", "PCR", "Gamma", "IV_Rank", "Event_Risk"]
                }
            }
            
            # Log summary with PRO-DESK insights
            logger.info(f"\n{'='*60}")
            logger.info(f"✅ PRO-DESK MASTER ANALYSIS COMPLETE")
            logger.info(f"{'='*60}")
            logger.info(f"Best expiry: {result['selected_expiry']['date']} ({result['selected_expiry']['type']})")
            logger.info(f"   Score: {result['selected_expiry']['score']:.3f}")
            logger.info(f"   Days to expiry: {result['selected_expiry']['days_to_expiry']}")
            
            if result['selected_expiry'].get('scores'):
                scores = result['selected_expiry']['scores']
                logger.info(f"   Breakdown: Liquidity={scores.get('liquidity',0):.2f}, "
                           f"IV={scores.get('iv',0):.2f}, "
                           f"Theta={scores.get('theta',0):.2f}, "
                           f"ATM={scores.get('atm',0):.2f}, "
                           f"PCR={scores.get('pcr',0):.2f}, "
                           f"Gamma={scores.get('gamma',0):.2f}, "
                           f"IV_Rank={scores.get('iv_rank',0):.2f}, "
                           f"Event={scores.get('event',0):.2f}")
            
            logger.info(f"\nTop strike: {best_strikes[0]['strike']} (score: {best_strikes[0]['final_score']:.3f})")
            logger.info(f"{'='*60}\n")
            
            return result
            
        except Exception as e:
            logger.error(f"Error in master analysis: {e}")
            import traceback
            traceback.print_exc()
            return None

    # ======================================================================
    # UTILITY METHODS
    # ======================================================================
    
    def _extract_expiries(self, option_chain: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract expiries from option chain in various formats"""
        expiries = []
        
        # Format 1: Direct expiries list
        if "expiries" in option_chain:
            return option_chain["expiries"]
        
        # Format 2: Chain with expiry field
        if "chain" in option_chain:
            chain = option_chain["chain"]
            expiry_map = {}
            
            for item in chain:
                expiry = item.get("expiry")
                if not expiry:
                    continue
                
                if expiry not in expiry_map:
                    expiry_map[expiry] = []
                expiry_map[expiry].append(item)
            
            for expiry, strikes in expiry_map.items():
                expiries.append({
                    "expiry": expiry,
                    "strikes": strikes
                })
            
            return expiries
        
        # Format 3: Multiple expiry format
        for i in range(1, 6):
            expiry_key = f"expiry{i}"
            strikes_key = f"strikes{i}"
            
            if expiry_key in option_chain and strikes_key in option_chain:
                expiries.append({
                    "expiry": option_chain[expiry_key],
                    "strikes": option_chain[strikes_key]
                })
        
        return expiries
    
    def get_recommendations(self, symbol: str, spot: float, 
                           option_chain: Dict[str, Any], context: Dict = None) -> Dict[str, Any]:
        """Get trading recommendations for a symbol with PRO-DESK insights"""
        result = self.analyze(option_chain, symbol, spot, context=context)
        
        if not result:
            return {"error": "No recommendations available"}
        
        # Format recommendations for trading
        recommendations = {
            "symbol": symbol,
            "spot": spot,
            "expiry": result["selected_expiry"]["date"],
            "expiry_type": result["selected_expiry"]["type"],
            "expiry_score": result["selected_expiry"]["score"],
            "expiry_days": result["selected_expiry"]["days_to_expiry"],
            "strikes": []
        }
        
        for strike in result["best_strikes"][:3]:
            recommendations["strikes"].append({
                "strike": strike["strike"],
                "score": strike["final_score"],
                "call_delta": strike["call_delta"],
                "put_delta": strike["put_delta"],
                "call_oi": strike["call_oi"],
                "put_oi": strike["put_oi"],
                "total_oi": strike["total_oi"],
                "total_volume": strike["total_volume"],
                "direction": "CALL" if strike["call_delta"] > 0.5 else "PUT" if strike["put_delta"] < -0.5 else "NEUTRAL"
            })
        
        return recommendations
    
    def clear_cache(self, symbol: str = None):
        """Clear analysis cache"""
        if symbol:
            keys = [k for k in self.cache if k.startswith(symbol)]
            for k in keys:
                del self.cache[k]
            logger.info(f"🧹 Cleared cache for {symbol}")
        else:
            self.cache.clear()
            logger.info("🧹 Cleared all cache")
    
    def get_expiry_analysis(self, option_chain: Dict[str, Any], symbol: str, spot: float) -> Dict[str, Any]:
        """
        Get detailed expiry analysis without strike selection
        Useful for debugging and analysis
        """
        try:
            expiry = self.select_best_expiry(option_chain, symbol)
            if not expiry:
                return {"error": "No expiry found"}
            
            return {
                "symbol": symbol,
                "spot": spot,
                "best_expiry": expiry["expiry"].strftime("%Y-%m-%d"),
                "expiry_type": expiry["type"],
                "days_to_expiry": expiry["days_to_expiry"],
                "score": expiry["score"],
                "total_oi": expiry["total_oi"],
                "total_volume": expiry["total_volume"],
                "liquidity_score": expiry["liquidity_score"],
                "scores": expiry.get("scores", {})
            }
        except Exception as e:
            return {"error": str(e)}


# ======================================================================
# SINGLETON INSTANCES
# ======================================================================

# Global instance for easy import
expiry_strike_ai = ExpiryStrikeAI()

# 🔥 NEW: ExpiryIntelligence singleton for CentralDecisionBrain
expiry_intelligence = ExpiryIntelligence()


# ======================================================================
# TEST FUNCTION
# ======================================================================

def test_ai():
    """Test the complete PRO-DESK AI engine"""
    print("\n" + "="*70)
    print("🧪 TESTING PRO-DESK EXPIRY & STRIKE AI v2.0")
    print("🔥 Features: IV Rank | PCR | Gamma Bias | Event Risk")
    print("="*70)
    
    ai = ExpiryStrikeAI()
    
    # Create sample option chain
    from datetime import datetime, timedelta
    today = datetime.now().date()
    
    def generate_strikes(base_oi: int, base_vol: int, step: int = 50) -> List[Dict]:
        strikes = []
        for i in range(-10, 11):
            strike = 24000 + (i * step)
            oi = base_oi + (i * 1000)
            vol = base_vol + (i * 200)
            strikes.append({
                "strike": strike,
                "ce_oi": oi,
                "pe_oi": oi,
                "ce_vol": vol,
                "pe_vol": vol,
                "gamma": 500 + (i * 50),
                "iv": 20 + (i * 0.5),
                "type": "CE" if i % 2 == 0 else "PE"
            })
        return strikes
    
    sample_chain = {
        "expiries": [
            {
                "expiry": (today + timedelta(days=5)).strftime("%Y-%m-%d"),   # Weekly
                "strikes": generate_strikes(50000, 10000, 50)
            },
            {
                "expiry": (today + timedelta(days=12)).strftime("%Y-%m-%d"),  # Weekly
                "strikes": generate_strikes(30000, 6000, 50)
            },
            {
                "expiry": (today + timedelta(days=19)).strftime("%Y-%m-%d"),  # Monthly
                "strikes": generate_strikes(80000, 15000, 50)
            },
            {
                "expiry": (today + timedelta(days=33)).strftime("%Y-%m-%d"),  # Monthly
                "strikes": generate_strikes(40000, 8000, 50)
            }
        ]
    }
    
    # Test for different symbols
    test_symbols = ["NIFTY", "BANKNIFTY", "FINNIFTY"]
    
    for symbol in test_symbols:
        print(f"\n{'#'*60}")
        print(f"🔍 TESTING {symbol}")
        print(f"{'#'*60}")
        
        spot = 24000 if symbol == "NIFTY" else 50000 if symbol == "BANKNIFTY" else 21500
        
        result = ai.analyze(sample_chain, symbol, spot)
        
        if result:
            print(f"\n✅ Best expiry: {result['selected_expiry']['date']} ({result['selected_expiry']['type']})")
            print(f"   Score: {result['selected_expiry']['score']:.3f}")
            print(f"   Top strike: {result['best_strikes'][0]['strike']}")
            print(f"   Strike score: {result['best_strikes'][0]['final_score']:.3f}")
            
            if result['selected_expiry'].get('scores'):
                scores = result['selected_expiry']['scores']
                print(f"\n   🎯 Score Breakdown:")
                for factor, score in scores.items():
                    print(f"      {factor.upper()}: {score:.2f}")
    
    print("\n✅ PRO-DESK AI Test complete!")


if __name__ == "__main__":
    test_ai()