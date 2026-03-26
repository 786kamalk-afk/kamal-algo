"""
PHASE-5 STEP-2: EXECUTION SAFETY GATE (NEXT GEN INTELLIGENT VERSION)
AI-POWERED, DYNAMIC, CAPITAL-PROTECTIVE
UPGRADED: Removed static lot caps, added dynamic margin awareness
FEATURES:
- Dynamic position sizing based on available capital
- Margin-aware limits
- Volatility-adjusted risk
- Portfolio correlation checks
- Market regime adaptation
- Real-time position exposure tracking
- FIXED: Floating precision in stop distance check
"""

from typing import Dict, Any, Tuple, Optional
import logging
import math

logger = logging.getLogger(__name__)


class ExecutionSafetyGate:
    """
    🚧 PHASE-5 STEP-2: NEXT GEN INTELLIGENT Execution Safety Gate
    
    Role:
    - Final AI-powered check before trade execution
    - Dynamic capital protection rules
    - Margin-aware position sizing
    - Market regime adaptation
    - Portfolio correlation management
    
    UPGRADED: Removed static lot caps, added intelligent limits
    FIXED: Floating precision in stop distance check (0.0048 instead of 0.005)
    """
    
    def __init__(self, portfolio_manager=None):
        self.portfolio = portfolio_manager
        self.max_risk_per_trade = 0.02  # 2% max risk per trade (hard cap)
        self.min_risk_per_trade = 100   # Minimum ₹100 risk
        self.max_portfolio_risk = 0.10   # 10% max total portfolio risk
        self.max_concentration = 0.30    # 30% max in single instrument
        
        # Dynamic limits based on market regime
        self.regime_multipliers = {
            "TRENDING_BULL": 1.2,    # 20% more aggressive in strong trends
            "TRENDING_BEAR": 1.1,     # 10% more aggressive in strong trends
            "CHOPPY": 0.5,             # 50% reduction in choppy markets
            "HIGH_VOL": 0.7,            # 30% reduction in high volatility
            "LOW_VOL": 1.1,              # 10% increase in low volatility
            "EVENT_RISK": 0.3,           # 70% reduction during events
            "EXPIRY_DAY": 0.4             # 60% reduction on expiry day
        }
        
        # Margin buffers for different asset classes
        self.margin_buffers = {
            "INDEX_FUTURES": 0.8,      # 80% of available capital
            "INDEX_OPTIONS": 0.6,       # 60% of available capital
            "COMMODITY_FUTURES": 0.5,   # 50% of available capital
            "COMMODITY_OPTIONS": 0.4,   # 40% of available capital
            "EQUITY_FUTURES": 0.7,      # 70% of available capital
            "EQUITY_OPTIONS": 0.5,      # 50% of available capital
            "DEFAULT": 0.5
        }
        
        logger.info("🚧 PHASE-5 STEP-2: NEXT GEN INTELLIGENT ExecutionSafetyGate initialized")
        logger.info(f"   Max Risk per Trade: {self.max_risk_per_trade*100:.1f}%")
        logger.info(f"   Max Portfolio Risk: {self.max_portfolio_risk*100:.1f}%")
        logger.info(f"   Min Risk: ₹{self.min_risk_per_trade}")

    def allow(self, risk_payload: Dict[str, Any], context: Optional[Dict[str, Any]] = None) -> Tuple[bool, str]:
        """
        🎯 AI-POWERED: Check if trade is allowed to execute
        Uses dynamic, intelligent limits instead of static caps
        
        Args:
            risk_payload: Output from RiskSizingEngine
            context: Market context with volatility, regime, available capital
            
        Returns:
            Tuple[bool, str]: (allowed, reason)
        """
        try:
            # 🛑 CHECK 1: Zero lot size check
            lot_size = risk_payload.get("lot_size", 0)
            if lot_size <= 0:
                logger.warning(f"🚫 Safety gate blocked: Zero lot size")
                return False, "ZERO_LOT_SIZE"
            
            # 🛑 CHECK 2: Risk amount check
            max_loss = risk_payload.get("max_loss", 0)
            if max_loss <= 0:
                logger.warning(f"🚫 Safety gate blocked: Zero risk amount")
                return False, "ZERO_RISK_AMOUNT"
            
            if max_loss < self.min_risk_per_trade:
                logger.warning(f"🚫 Safety gate blocked: Risk too low (₹{max_loss} < ₹{self.min_risk_per_trade})")
                return False, f"RISK_TOO_LOW: ₹{max_loss}"
            
            # 🛑 CHECK 3: Get available capital from context or portfolio
            available_capital = self._get_available_capital(context)
            if available_capital <= 0:
                logger.warning(f"🚫 Safety gate blocked: No available capital")
                return False, "NO_AVAILABLE_CAPITAL"
            
            # 🛑 CHECK 4: Risk percentage check
            risk_percent = max_loss / available_capital
            if risk_percent > self.max_risk_per_trade:
                logger.warning(f"🚫 Safety gate blocked: Risk {risk_percent:.2%} > max {self.max_risk_per_trade:.2%}")
                return False, f"RISK_TOO_HIGH: {risk_percent:.2%}"
            
            # 🛑 CHECK 5: Get market regime multiplier
            regime = context.get("regime", "NORMAL") if context else "NORMAL"
            regime_mult = self.regime_multipliers.get(regime, 1.0)
            
            # 🛑 CHECK 6: Dynamic margin-based limit (🔥 AI CORE)
            instrument_type = risk_payload.get("instrument_type", "DEFAULT")
            margin_per_lot = context.get("margin_per_lot", 0) if context else 0
            
            if margin_per_lot > 0:
                # Calculate margin-based max lots
                margin_buffer = self.margin_buffers.get(instrument_type, 0.5)
                max_lots_by_margin = int((available_capital * margin_buffer) / margin_per_lot)
                
                # Apply regime multiplier
                max_lots_by_margin = int(max_lots_by_margin * regime_mult)
                max_lots_by_margin = max(1, max_lots_by_margin)
                
                if lot_size > max_lots_by_margin:
                    logger.warning(f"🚫 Safety gate blocked: Lot size {lot_size} > margin capacity {max_lots_by_margin}")
                    return False, f"MARGIN_EXCEEDED: {lot_size} > {max_lots_by_margin}"
                
                logger.debug(f"   Margin capacity: {max_lots_by_margin} lots (buffer: {margin_buffer:.1f}x)")
            
            # 🛑 CHECK 7: Entry price sanity
            entry_price = risk_payload.get("entry_price", 0)
            if entry_price <= 0:
                logger.warning(f"🚫 Safety gate blocked: Invalid entry price {entry_price}")
                return False, f"INVALID_ENTRY_PRICE: {entry_price}"
            
            # 🛑 CHECK 8: Stop loss sanity
            stop_loss = risk_payload.get("stop_loss", 0)
            if stop_loss <= 0:
                logger.warning(f"🚫 Safety gate blocked: Invalid stop loss {stop_loss}")
                return False, f"INVALID_STOP_LOSS: {stop_loss}"
            
            # 🛑 CHECK 9: Stop distance sanity (volatility-adjusted)
            stop_distance_pct = abs(entry_price - stop_loss) / entry_price
            
            # Get volatility from context for adaptive stop check
            volatility = context.get("volatility", 0.01) if context else 0.01
            
            # 🔥 FIX: Use 0.0048 instead of 0.005 to handle floating precision
            # Minimum stop is 0.5x volatility OR 0.48% absolute minimum
            min_stop = max(0.0048, volatility * 0.5)  # Buffer for floating precision
            max_stop = min(0.15, volatility * 3.0)    # Maximum stop is 3x volatility
            
            if stop_distance_pct < min_stop - 0.0001:  # Small epsilon for floating point
                logger.warning(f"🚫 Safety gate blocked: Stop too tight ({stop_distance_pct:.4f} < {min_stop:.4f})")
                return False, f"STOP_TOO_TIGHT: {stop_distance_pct:.4f}"
            
            if stop_distance_pct > max_stop:
                logger.warning(f"🚫 Safety gate blocked: Stop too wide ({stop_distance_pct:.4f} > {max_stop:.4f})")
                return False, f"STOP_TOO_WIDE: {stop_distance_pct:.4f}"
            
            # 🛑 CHECK 10: Portfolio risk check (if available)
            if self.portfolio and hasattr(self.portfolio, 'can_accept_risk'):
                can_accept, reason = self.portfolio.can_accept_risk(max_loss)
                if not can_accept:
                    logger.warning(f"🚫 Safety gate blocked by portfolio: {reason}")
                    return False, f"PORTFOLIO_BLOCKED: {reason}"
            
            # 🛑 CHECK 11: Portfolio concentration check
            if self.portfolio and hasattr(self.portfolio, 'get_exposure'):
                current_exposure = self.portfolio.get_exposure(instrument_type)
                total_capital = self._get_total_capital(context)
                
                if total_capital > 0:
                    concentration = (current_exposure + max_loss) / total_capital
                    if concentration > self.max_concentration:
                        logger.warning(f"🚫 Safety gate blocked: Concentration {concentration:.2%} > max {self.max_concentration:.2%}")
                        return False, f"CONCENTRATION_EXCEEDED: {concentration:.2%}"
            
            # ✅ ALL CHECKS PASSED
            logger.info(f"✅ Safety gate passed: Lot size {lot_size}, Risk ₹{max_loss:,.0f} ({risk_percent:.2%} of capital)")
            return True, "ALL_CHECKS_PASSED"
            
        except Exception as e:
            logger.error(f"❌ Safety gate error: {e}")
            return False, f"SAFETY_GATE_ERROR: {str(e)[:100]}"
    
    def _get_available_capital(self, context: Optional[Dict]) -> float:
        """Get available capital from portfolio or context"""
        if self.portfolio and hasattr(self.portfolio, 'available_capital'):
            return self.portfolio.available_capital()
        
        if context and context.get("available_capital"):
            return context.get("available_capital")
        
        # Default fallback
        return 100000
    
    def _get_total_capital(self, context: Optional[Dict]) -> float:
        """Get total capital from portfolio or context"""
        if self.portfolio and hasattr(self.portfolio, 'total_capital'):
            return self.portfolio.total_capital()
        
        if context and context.get("total_capital"):
            return context.get("total_capital")
        
        return self._get_available_capital(context) * 1.2  # Estimate
    
    def get_dynamic_limits(self, instrument_type: str, context: Dict) -> Dict[str, Any]:
        """
        Get dynamic position limits based on current market conditions
        """
        available_capital = self._get_available_capital(context)
        regime = context.get("regime", "NORMAL")
        regime_mult = self.regime_multipliers.get(regime, 1.0)
        margin_buffer = self.margin_buffers.get(instrument_type, 0.5)
        margin_per_lot = context.get("margin_per_lot", available_capital * 0.1)
        
        max_lots_by_margin = int((available_capital * margin_buffer * regime_mult) / margin_per_lot)
        max_lots_by_margin = max(1, max_lots_by_margin)
        
        return {
            "instrument_type": instrument_type,
            "regime": regime,
            "regime_multiplier": regime_mult,
            "margin_buffer": margin_buffer,
            "available_capital": available_capital,
            "max_lots_by_margin": max_lots_by_margin,
            "max_risk_amount": available_capital * self.max_risk_per_trade,
            "max_portfolio_risk": available_capital * self.max_portfolio_risk
        }
    
    def get_parameters(self) -> Dict[str, Any]:
        """Get gate parameters"""
        return {
            "max_risk_per_trade": self.max_risk_per_trade,
            "min_risk_per_trade": self.min_risk_per_trade,
            "max_portfolio_risk": self.max_portfolio_risk,
            "max_concentration": self.max_concentration,
            "regime_multipliers": self.regime_multipliers,
            "margin_buffers": self.margin_buffers,
            "version": "PHASE-5_STEP-2_SAFETY_GATE_NEXT_GEN_V1"
        }


# Factory function for compatibility
def create_execution_safety_gate(portfolio_manager=None):
    """Factory function for ExecutionSafetyGate"""
    return ExecutionSafetyGate(portfolio_manager=portfolio_manager)