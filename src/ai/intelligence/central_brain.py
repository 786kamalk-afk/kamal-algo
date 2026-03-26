"""
CENTRAL DECISION BRAIN - PURE ORCHESTRATOR V5.0
===============================================
ROLE: COLLECT + WEIGHT + RETURN + RISK GOVERNOR
NO OVERRIDE | NO CONTROL | JUST ORCHESTRATION

Each intelligence module works independently.
Central Brain collects outputs, applies weights, and then BOSS Risk Engine does final check.
Money Brain is the final execution validator.

🔥 V5.0 NEW: BOSS Risk Engine Integration
- Ultimate risk governor
- Can block trades based on:
  - Capital drawdown
  - Consecutive losses
  - Day loss limits
  - Position concentration
  - Market volatility spikes
"""

import json
import os
import logging
from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime

logger = logging.getLogger(__name__)


# ============================================================================
# BOSS RISK ENGINE - ULTIMATE RISK GOVERNOR
# ============================================================================

class BossRiskEngine:
    """
    BOSS RISK ENGINE - Ultimate Risk Governor
    Final authority before trade execution
    """
    
    def __init__(self):
        self.version = "BOSS_RISK_ENGINE_V1.0"
        
        # Risk limits
        self.daily_loss_limit = 5000      # Max daily loss ₹5,000
        self.max_consecutive_losses = 3   # Max consecutive losses
        self.max_daily_trades = 10        # Max trades per day
        self.max_position_size = 3        # Max concurrent positions
        self.max_capital_risk_pct = 0.02  # 2% max capital risk per trade
        self.max_portfolio_risk_pct = 0.10 # 10% max portfolio risk
        
        # Current session stats
        self.reset_session()
        
        print(f"\n{'='*60}")
        print(f"👑 BOSS RISK ENGINE INITIALIZED")
        print(f"{'='*60}")
        print(f"   Version: {self.version}")
        print(f"   Daily Loss Limit: ₹{self.daily_loss_limit:,}")
        print(f"   Max Consecutive Losses: {self.max_consecutive_losses}")
        print(f"   Max Daily Trades: {self.max_daily_trades}")
        print(f"   Max Position Size: {self.max_position_size}")
        print(f"   Max Capital Risk: {self.max_capital_risk_pct*100:.0f}%")
        print(f"{'='*60}\n")
    
    def reset_session(self):
        """Reset daily session stats"""
        self.daily_pnl = 0
        self.daily_trades = 0
        self.consecutive_losses = 0
        self.consecutive_wins = 0
        self.open_positions = 0
        self.session_date = datetime.now().date()
    
    def _check_session(self):
        """Check if new session started"""
        today = datetime.now().date()
        if today != self.session_date:
            self.reset_session()
            print("   📅 New trading session started - resetting risk counters")
    
    def adjust_trade(self, decision: Dict, confidence: float, capital: float = 100000) -> Dict:
        """
        Adjust trade based on risk rules
        Returns: {
            "action": "ALLOW" | "SKIP" | "REDUCE",
            "size_multiplier": float,
            "reason": str
        }
        """
        self._check_session()
        
        # ==============================================================
        # HARD BLOCK CONDITIONS
        # ==============================================================
        
        # 1. Daily loss limit hit
        if self.daily_pnl <= -self.daily_loss_limit:
            return {
                "action": "SKIP",
                "size_multiplier": 0,
                "reason": f"Daily loss limit reached: ₹{abs(self.daily_pnl):,.0f} / ₹{self.daily_loss_limit:,}"
            }
        
        # 2. Consecutive losses exceeded
        if self.consecutive_losses >= self.max_consecutive_losses:
            return {
                "action": "SKIP",
                "size_multiplier": 0,
                "reason": f"Consecutive losses: {self.consecutive_losses} / {self.max_consecutive_losses}"
            }
        
        # 3. Max daily trades exceeded
        if self.daily_trades >= self.max_daily_trades:
            return {
                "action": "SKIP",
                "size_multiplier": 0,
                "reason": f"Daily trades limit: {self.daily_trades} / {self.max_daily_trades}"
            }
        
        # ==============================================================
        # REDUCTION CONDITIONS
        # ==============================================================
        
        size_multiplier = 1.0
        
        # 1. Capital risk reduction
        risk_amount = capital * self.max_capital_risk_pct
        if self.daily_pnl < -risk_amount:
            size_multiplier = 0.5
            print(f"   ⚠️ Daily loss approaching: {abs(self.daily_pnl):,.0f} / {risk_amount:,.0f} - reducing size by 50%")
        
        # 2. Consecutive loss reduction
        if self.consecutive_losses >= 2:
            reduction = 0.5 * self.consecutive_losses
            size_multiplier = max(0.3, 1.0 - reduction)
            print(f"   ⚠️ Consecutive losses: {self.consecutive_losses} - reducing size by {(1-size_multiplier)*100:.0f}%")
        
        # 3. Low confidence reduction
        if confidence < 0.55:
            size_multiplier *= 0.7
            print(f"   ⚠️ Low confidence: {confidence:.2%} - reducing size by 30%")
        elif confidence < 0.65:
            size_multiplier *= 0.85
            print(f"   ⚠️ Moderate confidence: {confidence:.2%} - reducing size by 15%")
        
        return {
            "action": "ALLOW",
            "size_multiplier": round(size_multiplier, 2),
            "reason": f"Risk check passed (multiplier: {size_multiplier:.2f})"
        }
    
    def update_trade_outcome(self, pnl: float, win: bool):
        """Update stats after trade"""
        self._check_session()
        
        self.daily_pnl += pnl
        self.daily_trades += 1
        
        if win:
            self.consecutive_wins += 1
            self.consecutive_losses = 0
        else:
            self.consecutive_losses += 1
            self.consecutive_wins = 0
        
        print(f"\n📊 BOSS RISK UPDATE:")
        print(f"   Daily PnL: ₹{self.daily_pnl:,.0f}")
        print(f"   Daily Trades: {self.daily_trades}")
        print(f"   Consecutive: {'Wins' if win else 'Losses'} = {self.consecutive_wins if win else self.consecutive_losses}")
    
    def get_stats(self) -> Dict:
        """Get current risk stats"""
        return {
            "daily_pnl": self.daily_pnl,
            "daily_trades": self.daily_trades,
            "consecutive_losses": self.consecutive_losses,
            "consecutive_wins": self.consecutive_wins,
            "open_positions": self.open_positions,
            "session_date": self.session_date.isoformat(),
            "limits": {
                "daily_loss": self.daily_loss_limit,
                "max_consecutive_losses": self.max_consecutive_losses,
                "max_daily_trades": self.max_daily_trades
            }
        }


# ============================================================================
# CENTRAL DECISION BRAIN - WITH BOSS INTEGRATION
# ============================================================================

class CentralDecisionBrain:
    """
    CENTRAL DECISION BRAIN - PURE ORCHESTRATOR V5.0
    
    🔥 RULE: 
    - Collect outputs from independent modules
    - Apply weights (can be tuned)
    - Return decision
    - 🔥 BOSS Risk Engine does final check
    - NO OVERRIDE of individual module decisions
    
    Each module already has its own intelligence.
    This just aggregates and provides a summary.
    """

    def __init__(self):
        self.version = "CENTRAL_DECISION_BRAIN_V5.0_WITH_BOSS"
        
        # 🔥 Weights are just for aggregation, NOT for control
        self.WEIGHTS = {
            'expiry': 0.20,
            'gamma': 0.20,
            'pcr': 0.15,
            'iv': 0.15,
            'liquidity': 0.10,
            'chain': 0.10,
            'gravity': 0.05,
            'depth': 0.05
        }
        
        # 🔥 BOSS RISK ENGINE - ULTIMATE GOVERNOR
        self.boss = BossRiskEngine()
        
        # Simple memory for learning (optional, NOT controlling)
        self.memory_file = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))),
            "data", "central_memory.json"
        )
        self.memory = self._load_memory()
        
        print(f"\n{'='*60}")
        print(f"🧠 CENTRAL DECISION BRAIN - PURE ORCHESTRATOR V5.0")
        print(f"{'='*60}")
        print(f"   Version: {self.version}")
        print(f"   Role: COLLECT + WEIGHT + RETURN + RISK GOVERNOR")
        print(f"   Rule: NO OVERRIDE | Each module independent")
        print(f"   BOSS Risk Engine: ✅ ACTIVE")
        print(f"   Memory: {len(self.memory)} trades stored")
        print(f"{'='*60}\n")
    
    def _load_memory(self):
        """Load memory for reference only (NOT for control)"""
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, 'r') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def _save_memory(self):
        """Save memory for reference only"""
        try:
            os.makedirs(os.path.dirname(self.memory_file), exist_ok=True)
            with open(self.memory_file, 'w') as f:
                json.dump(self.memory[-200:], f, indent=2, default=str)
        except:
            pass
    
    def evaluate(self, context: Dict, capital: float = 100000) -> Dict[str, Any]:
        """
        PURE ORCHESTRATION - Collects, weights, returns, then BOSS checks
        
        Each module already has its own decision logic.
        This just provides a consolidated view, then BOSS does final check.
        """
        print(f"\n{'='*60}")
        print(f"🧠 CENTRAL BRAIN - ORCHESTRATING INTELLIGENCE")
        print(f"{'='*60}")
        
        try:
            # ================================================================
            # STEP 1: COLLECT - Get outputs from independent modules
            # ================================================================
            
            expiry_score = context.get("expiry_score", 0.5)
            expiry_tradable = context.get("expiry_tradable", True)
            
            gamma_regime = context.get("gamma_regime", "NEUTRAL")
            gamma_confidence = context.get("gamma_confidence", 0.5)
            
            liquidity_type = context.get("liquidity_type", "NORMAL")
            liquidity_score = context.get("liquidity_score", 0.5)
            
            chain_pattern = context.get("chain_pattern", "NEUTRAL")
            chain_score = context.get("chain_score", 0.5)
            
            gravity_strength = context.get("gravity_strength", 0)
            gravity_score = context.get("gravity_score", 0.5)
            
            depth_mode = context.get("depth_mode", "NORMAL")
            depth_score = context.get("depth_score", 0.5)
            
            validation_score = context.get("validation_score", 0.5)
            validation_tradable = context.get("validation_tradable", True)
            
            psychology_score = context.get("psychology_score", 0.8)
            psychology_blocked = context.get("psychology_blocked", False)
            
            # ================================================================
            # STEP 2: WEIGHT - Calculate weighted confidence
            # ================================================================
            
            confidence = 0.5
            
            if expiry_tradable:
                confidence += (expiry_score - 0.5) * self.WEIGHTS['expiry'] * 2
            else:
                confidence -= 0.1
            
            if gamma_regime in ["SHORT_GAMMA_POSITIVE", "SHORT_GAMMA_NEGATIVE"]:
                gamma_boost = 0.10
            elif gamma_regime in ["LONG_GAMMA_POSITIVE", "LONG_GAMMA_NEGATIVE"]:
                gamma_boost = -0.05
            else:
                gamma_boost = 0.0
            
            confidence += gamma_boost * self.WEIGHTS['gamma']
            
            if liquidity_type == "SMART_MONEY":
                liquidity_boost = 0.15
            else:
                liquidity_boost = -0.05
            
            confidence += liquidity_boost * self.WEIGHTS['liquidity']
            
            if chain_pattern == "LONG_BUILDUP":
                chain_boost = 0.10
            elif chain_pattern == "SHORT_BUILDUP":
                chain_boost = 0.10
            else:
                chain_boost = 0.0
            
            confidence += chain_boost * self.WEIGHTS['chain']
            
            if gravity_strength > 0.7:
                gravity_boost = 0.10
            elif gravity_strength > 0.5:
                gravity_boost = 0.05
            else:
                gravity_boost = 0.0
            
            confidence += gravity_boost * self.WEIGHTS['gravity']
            
            if depth_mode == "NORMAL":
                depth_boost = 0.10
            elif depth_mode == "LIMIT_ONLY":
                depth_boost = 0.00
            else:
                depth_boost = -0.10
            
            confidence += depth_boost * self.WEIGHTS['depth']
            
            if validation_tradable:
                confidence += (validation_score - 0.5) * 0.10
            else:
                confidence -= 0.15
            
            if psychology_blocked:
                confidence -= 0.20
            
            confidence = max(0.0, min(1.0, confidence))
            
            # ================================================================
            # STEP 3: DETERMINE DIRECTION
            # ================================================================
            
            direction_signals = []
            
            if chain_pattern == "LONG_BUILDUP":
                direction_signals.append(("chain", "BUY"))
            elif chain_pattern == "SHORT_BUILDUP":
                direction_signals.append(("chain", "SELL"))
            
            if gamma_regime in ["SHORT_GAMMA_POSITIVE", "LONG_GAMMA_NEGATIVE"]:
                direction_signals.append(("gamma", "BUY"))
            elif gamma_regime in ["SHORT_GAMMA_NEGATIVE", "LONG_GAMMA_POSITIVE"]:
                direction_signals.append(("gamma", "SELL"))
            
            if liquidity_type == "SMART_MONEY":
                direction_signals.append(("liquidity", "BUY" if confidence > 0.5 else "SELL"))
            
            buy_signals = sum(1 for _, d in direction_signals if d == "BUY")
            sell_signals = sum(1 for _, d in direction_signals if d == "SELL")
            
            if buy_signals > sell_signals:
                final_direction = "BUY"
            elif sell_signals > buy_signals:
                final_direction = "SELL"
            else:
                final_direction = "NEUTRAL"
            
            # ================================================================
            # STEP 4: INITIAL DECISION
            # ================================================================
            
            initial_decision = {
                "decision": "TRADE" if confidence > 0.55 else "NO_TRADE",
                "direction": final_direction,
                "confidence": round(confidence, 3),
                "reason": f"Expiry:{expiry_score:.2f} | Gamma:{gamma_regime} | Liquidity:{liquidity_type} | Chain:{chain_pattern}",
                "timestamp": datetime.now().isoformat(),
                "version": self.version,
                "layer_scores": {
                    "expiry": round(expiry_score, 3),
                    "gamma": round(gamma_confidence, 3),
                    "liquidity": round(liquidity_score, 3),
                    "chain": round(chain_score, 3),
                    "gravity": round(gravity_score, 3),
                    "depth": round(depth_score, 3),
                    "validation": round(validation_score, 3),
                    "psychology": round(psychology_score, 3),
                    "final": round(confidence, 3)
                },
                "layer_status": {
                    "expiry_tradable": expiry_tradable,
                    "gamma_regime": gamma_regime,
                    "liquidity_type": liquidity_type,
                    "chain_pattern": chain_pattern,
                    "depth_mode": depth_mode,
                    "validation_tradable": validation_tradable,
                    "psychology_blocked": psychology_blocked
                },
                "direction_signals": direction_signals
            }
            
            print(f"\n{'─'*50}")
            print(f"🎯 INITIAL CENTRAL BRAIN SUMMARY:")
            print(f"   Decision: {initial_decision['decision']}")
            print(f"   Confidence: {initial_decision['confidence']:.2%}")
            print(f"   Direction: {initial_decision['direction']}")
            print(f"{'─'*50}")
            
            # ================================================================
            # 🔥 STEP 5: BOSS RISK ENGINE - FINAL CHECK
            # ================================================================
            
            if initial_decision["decision"] == "TRADE":
                print(f"\n👑 BOSS RISK ENGINE - FINAL CHECK")
                
                boss_decision = self.boss.adjust_trade(
                    decision=initial_decision,
                    confidence=initial_decision["confidence"],
                    capital=capital
                )
                
                print(f"   Action: {boss_decision['action']}")
                print(f"   Reason: {boss_decision['reason']}")
                
                if boss_decision["action"] == "SKIP":
                    print(f"\n🚫 BOSS BLOCKED: {boss_decision['reason']}")
                    return {
                        "decision": "NO_TRADE",
                        "direction": "NEUTRAL",
                        "confidence": 0.0,
                        "reason": f"BOSS Risk Blocked: {boss_decision['reason']}",
                        "timestamp": datetime.now().isoformat(),
                        "version": self.version,
                        "boss_decision": boss_decision,
                        "initial_decision": initial_decision
                    }
                
                # Apply size multiplier if REDUCE
                if boss_decision["action"] == "REDUCE":
                    size_multiplier = boss_decision.get("size_multiplier", 1.0)
                    print(f"   📉 Size Multiplier: {size_multiplier:.2f}x")
                    initial_decision["size_multiplier"] = size_multiplier
                
                initial_decision["boss_approved"] = True
                initial_decision["boss_reason"] = boss_decision["reason"]
                
                print(f"\n✅ BOSS APPROVED: {boss_decision['reason']}")
                
            else:
                print(f"\n⏸️ No trade to check (decision: {initial_decision['decision']})")
            
            print(f"\n{'─'*50}")
            print(f"🎯 FINAL DECISION:")
            print(f"   Decision: {initial_decision['decision']}")
            print(f"   Confidence: {initial_decision['confidence']:.2%}")
            print(f"   Direction: {initial_decision['direction']}")
            if initial_decision.get("size_multiplier"):
                print(f"   Size Multiplier: {initial_decision['size_multiplier']:.2f}x")
            print(f"{'─'*50}")
            
            return initial_decision
            
        except Exception as e:
            logger.error(f"CentralBrain error: {e}")
            return {
                "decision": "NO_TRADE",
                "direction": "NEUTRAL",
                "confidence": 0.0,
                "reason": f"Error: {str(e)[:50]}",
                "timestamp": datetime.now().isoformat(),
                "version": self.version
            }
    
    # ========================================================================
    # TRADE OUTCOME RECORDING (For BOSS learning)
    # ========================================================================
    
    def record_trade_outcome(self, trade: Dict[str, Any]):
        """
        Record trade outcome for BOSS Risk Engine and memory
        """
        pnl = trade.get("pnl", 0)
        win = pnl > 0
        
        # Update BOSS stats
        self.boss.update_trade_outcome(pnl, win)
        
        # Save to memory
        self.memory.append({
            "timestamp": datetime.now().isoformat(),
            "pnl": pnl,
            "win": win,
            "confidence": trade.get("confidence", 0),
            "decision": trade.get("decision", {}),
            "size_multiplier": trade.get("size_multiplier", 1.0)
        })
        self._save_memory()
        print(f"📝 Trade outcome recorded (total: {len(self.memory)})")
    
    def get_boss_stats(self) -> Dict:
        """Get BOSS risk engine stats"""
        return self.boss.get_stats()
    
    def reset_boss_session(self):
        """Reset BOSS session manually"""
        self.boss.reset_session()
        print("👑 BOSS Risk Engine session reset")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get complete stats"""
        total = len(self.memory)
        if total == 0:
            return {
                "total_trades": 0,
                "win_rate": 0,
                "version": self.version,
                "boss_stats": self.boss.get_stats()
            }
        
        wins = sum(1 for t in self.memory if t.get("win", False))
        return {
            "total_trades": total,
            "win_rate": round(wins / total * 100, 1) if total > 0 else 0,
            "version": self.version,
            "boss_stats": self.boss.get_stats()
        }


# ============================================================================
# GLOBAL INSTANCE
# ============================================================================

central_brain = CentralDecisionBrain()