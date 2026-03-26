from __future__ import annotations
import os, torch
DEVICE = "cuda" if torch.cuda.is_available() and os.getenv("USE_GPU") == "1" else "cpu"
# -*- coding: utf-8 -*-
"""
Sharpe DeepSeek Quantum AI - Trading Engine (INTELLIGENCE-CENTRIC)
===================================================================
Author: Sharpe AI Systems
Core fusion engine for AI-based trade EXECUTION (not decision).
INTELLIGENCE now decides, FUSION validates and executes.
FIXED: String return handling for AI signals
"""

import os
import sys
import math
import random
import numpy as np
import torch
import pandas as pd
import traceback
from typing import Dict, List, Optional, Any, Tuple
import datetime
from datetime import datetime as dt

# ============================================================================
# INTELLIGENT IMPORT HANDLING WITH FALLBACKS
# ============================================================================

class FallbackModule:
    """Intelligent fallback for missing modules - preserves system flow"""
    def __init__(self, module_name):
        self.module_name = module_name
        print(f"⚠️  Using fallback for: {module_name}")
    
    def __getattr__(self, name):
        return lambda *args, **kwargs: {"status": "fallback", "module": self.module_name}

# PRIMARY IMPORT: TRADE INTELLIGENCE ORCHESTRATOR
try:
    from src.ai.intelligence.core.trade_intelligence_orchestrator import TradeIntelligenceOrchestrator
    print("✅ TradeIntelligenceOrchestrator loaded")
except ImportError:
    print("⚠️  TradeIntelligenceOrchestrator not found, using fallback")
    class TradeIntelligenceOrchestrator:
        def evaluate(self, context):
            return {
                "allow_trade": False,
                "reason": "Fallback mode - no intelligence available",
                "confidence": 0.0,
                "status": "FALLBACK"
            }

# Fusion Engine Core Imports (MATH ONLY)
try:
    from src.ai.fusion_engine.confidence_calculator import ConfidenceCalculator
    print("✅ ConfidenceCalculator loaded")
except ImportError:
    print("⚠️  ConfidenceCalculator not found, using fallback")
    class ConfidenceCalculator:
        def calculate_coherence(self, signals):
            return 0.8 if signals else 0.5

try:
    from src.ai.fusion_engine.weight_optimizer import WeightOptimizer
    print("✅ WeightOptimizer loaded")
except ImportError:
    print("⚠️  WeightOptimizer not found, using fallback")
    class WeightOptimizer(FallbackModule):
        def optimize(self, signals):
            return [0.5 for _ in signals]

try:
    from src.ai.fusion_engine.voting_system import VotingSystem
    print("✅ VotingSystem loaded")
except ImportError:
    print("⚠️  VotingSystem not found, using fallback")
    class VotingSystem(FallbackModule):
        def vote(self, signals):
            return {"signal": "HOLD", "confidence": 0.5}

try:
    from src.ai.fusion_engine.risk_manager import RiskManager
    print("✅ RiskManager loaded")
except ImportError:
    print("⚠️  RiskManager not found, using fallback")
    class RiskManager(FallbackModule):
        def validate_trade(self, trade_payload):
            return {"approved": True, "risk_score": 0.3, "flags": []}

try:
    from src.ai.fusion_engine.fusion_context_manager import FusionContextManager
    print("✅ FusionContextManager loaded")
except ImportError:
    print("⚠️  FusionContextManager not found, using fallback")
    class FusionContextManager:
        def build(self, market_data):
            return {"market_data": market_data, "timestamp": dt.now().isoformat()}

try:
    from src.ai.fusion_engine.fusion_logger import FusionLogger
    print("✅ FusionLogger loaded")
except ImportError:
    print("⚠️  FusionLogger not found, using fallback")
    class FusionLogger:
        def log(self, module, message):
            print(f"[FUSION-LOG] {module}: {message}")

# ============================================================================
# INTELLIGENCE-CENTRIC TRADING ENGINE (NEW ARCHITECTURE)
# ============================================================================

class TradingEngine:
    """
    INTELLIGENCE-CENTRIC Trading Engine
    ====================================
    • INTELLIGENCE decides trades (human-trader brain)
    • FUSION validates math and executes
    • No decision power in fusion layer
    """
    
    def __init__(self, mode: str = "INTELLIGENT", **kwargs):
        """
        Initialize with INTELLIGENCE as decision authority
        """
        self.mode = mode
        self.version = "TRADING_ENGINE_V6.0_INTELLIGENCE_CENTRIC"
        
        # DECISION AUTHORITY
        self.intelligence = TradeIntelligenceOrchestrator()
        
        # FUSION MATH VALIDATORS
        self.context_manager = FusionContextManager()
        self.confidence_calculator = ConfidenceCalculator()
        self.risk_manager = RiskManager()
        self.voting_system = VotingSystem()
        self.weight_optimizer = WeightOptimizer()
        
        # LOGGING
        self.logger = FusionLogger()
        
        # EXECUTION STATE
        self.active_positions = []
        self.trade_history = []
        
        print(f"🧠 INTELLIGENCE-CENTRIC Trading Engine v{self.version}")
        print(f"   Mode: {mode}")
        print(f"   Architecture: INTELLIGENCE → DECIDES | FUSION → VALIDATES/EXECUTES")
        self.logger.log("EngineInit", f"Initialized in {mode} mode")
    
    # ------------------------------------------------------------------------
    # 🔥 FIX 1: Safe AI result handler
    # ------------------------------------------------------------------------
    
    def _safe_ai_result(self, ai_result: Any) -> Dict[str, Any]:
        """
        Safely convert AI result to dictionary format
        Handles strings, None, and other types gracefully
        """
        try:
            # Case 1: None or invalid
            if ai_result is None:
                self.logger.log("AISafety", "AI returned None, using default")
                return {
                    "allow_trade": False,
                    "reason": "AI returned None",
                    "confidence": 0.0,
                    "status": "FALLBACK"
                }
            
            # Case 2: String
            if isinstance(ai_result, str):
                self.logger.log("AISafety", f"⚠️ AI returned string: '{ai_result}', converting to dict")
                print(f"🔍 DEBUG - String detected: '{ai_result}'")
                return {
                    "allow_trade": ai_result.upper() in ["BUY", "SELL", "TRADE"],
                    "signal": ai_result,
                    "reason": f"AI string response: {ai_result}",
                    "confidence": 0.5,
                    "instrument": "NIFTY",
                    "status": "STRING_FALLBACK"
                }
            
            # Case 3: Dictionary
            if isinstance(ai_result, dict):
                return ai_result
            
            # Case 4: Other types (int, float, list, etc.)
            self.logger.log("AISafety", f"AI returned unexpected type: {type(ai_result)}")
            print(f"🔍 DEBUG - Unexpected type: {type(ai_result)}")
            return {
                "allow_trade": False,
                "reason": f"Unexpected AI output type: {type(ai_result)}",
                "confidence": 0.0,
                "status": "TYPE_ERROR"
            }
            
        except Exception as e:
            self.logger.log("AISafety", f"Error handling AI result: {e}")
            print(f"🔍 DEBUG - Exception: {e}")
            traceback.print_exc()
            return {
                "allow_trade": False,
                "reason": f"AI safety handler error: {str(e)}",
                "confidence": 0.0,
                "status": "SAFETY_ERROR"
            }
    
    def _validate_with_fusion(self, intelligence_payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        FUSION validates math, NOT logic
        Returns validation result
        """
        validation_result = {
            "approved": False,
            "risk_score": 1.0,
            "confidence_boost": 0.0,
            "warnings": [],
            "fusion_checks": {}
        }
        
        try:
            # 1. Validate confidence coherence
            signals = intelligence_payload.get("supporting_signals", [])
            if signals:
                coherence = self.confidence_calculator.calculate_coherence(signals)
                validation_result["fusion_checks"]["coherence"] = coherence
                
                if coherence < 0.3:
                    validation_result["warnings"].append("Low signal coherence")
            
            # 2. Risk validation
            risk_validation = self.risk_manager.validate_trade(intelligence_payload)
            if not risk_validation.get("approved", False):
                validation_result["warnings"].extend(risk_validation.get("flags", []))
                validation_result["fusion_checks"]["risk_validation"] = "FAILED"
            else:
                validation_result["fusion_checks"]["risk_validation"] = "PASSED"
            
            # 3. Weight optimization check
            if signals:
                weights = self.weight_optimizer.optimize(signals)
                validation_result["fusion_checks"]["weights"] = weights
            
            # 4. Voting consistency (optional)
            vote_result = self.voting_system.vote(signals)
            validation_result["fusion_checks"]["voting"] = vote_result
            
            # Determine final approval
            approval_criteria = [
                risk_validation.get("approved", False),
                len([w for w in validation_result.get("warnings", []) if "CRITICAL" in w]) == 0
            ]
            
            validation_result["approved"] = all(approval_criteria)
            validation_result["risk_score"] = risk_validation.get("risk_score", 1.0)
            
        except Exception as e:
            self.logger.log("FusionValidation", f"Validation error: {e}")
            validation_result["warnings"].append(f"Validation error: {str(e)}")
        
        return validation_result
    
    def _execute_trade(self, intelligence_payload: Dict[str, Any], 
                      validation_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute validated trade from intelligence
        """
        try:
            # Extract trade details from intelligence payload
            instrument = intelligence_payload.get("instrument", "UNKNOWN")
            structure = intelligence_payload.get("structure", "DIRECTIONAL")
            confidence = intelligence_payload.get("confidence", 50)
            
            # Generate execution parameters
            entry_price = intelligence_payload.get("entry", np.random.uniform(100, 120))
            stop_loss = intelligence_payload.get("sl", entry_price * 0.98)
            target_price = intelligence_payload.get("target", entry_price * 1.04)
            
            # Create trade execution record
            trade_execution = {
                "instrument": instrument,
                "structure": structure,
                "entry": round(float(entry_price), 2),
                "stop_loss": round(float(stop_loss), 2),
                "target": round(float(target_price), 2),
                "confidence": confidence,
                "risk_score": validation_result.get("risk_score", 1.0),
                "intelligence_timestamp": intelligence_payload.get("timestamp"),
                "execution_timestamp": dt.now().isoformat(),
                "status": "EXECUTED",
                "validation": validation_result
            }
            
            # Add to active positions
            self.active_positions.append(trade_execution)
            self.trade_history.append(trade_execution)
            
            self.logger.log("TradeExecution", f"Executed: {instrument} {structure}")
            
            return {
                "status": "EXECUTED",
                "trade": trade_execution,
                "message": f"Trade executed successfully"
            }
            
        except Exception as e:
            self.logger.log("TradeExecution", f"Execution failed: {e}")
            return {
                "status": "EXECUTION_FAILED",
                "error": str(e),
                "trade": intelligence_payload
            }
    
    def run(self, market_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        MAIN EXECUTION FLOW:
        1. Build context from market data
        2. Ask INTELLIGENCE what to do
        3. If allowed, validate with FUSION (math only)
        4. Execute if validation passes
        
        🔥 FIX: Always returns dictionary, never string
        """
        self.logger.log("EngineRun", f"Starting execution with {len(market_data.get('closes', []))} data points")
        print(f"🔍 DEBUG - run() called with market_data type: {type(market_data)}")
        
        # 🔥 FIX: Validate input type
        if not isinstance(market_data, dict):
            self.logger.log("EngineRun", f"❌ Invalid market_data type: {type(market_data)}")
            return {
                "status": "NO_TRADE",
                "reason": f"Invalid input type: {type(market_data)}",
                "timestamp": dt.now().isoformat()
            }
        
        try:
            # 1️⃣ Build context
            context = self.context_manager.build(market_data)
            print(f"🔍 DEBUG - Context built: {type(context)}")
            
            # 2️⃣ Ask INTELLIGENCE what to do (DECISION AUTHORITY)
            raw_intelligence_result = self.intelligence.evaluate(context)
            print(f"🔍 DEBUG - Intelligence returned type: {type(raw_intelligence_result)}")
            if isinstance(raw_intelligence_result, str):
                print(f"🔍 DEBUG - Intelligence returned STRING: '{raw_intelligence_result}'")
            
            # 🔥 FIX: Safely handle any return type (especially strings)
            if raw_intelligence_result is None:
                intelligence_result = {
                    "allow_trade": False,
                    "reason": "Intelligence returned None",
                    "confidence": 0.0,
                    "status": "FALLBACK"
                }
            elif isinstance(raw_intelligence_result, str):
                self.logger.log("IntelligenceCheck", f"⚠️ Intelligence returned string: {raw_intelligence_result}")
                intelligence_result = {
                    "allow_trade": raw_intelligence_result.upper() in ["BUY", "SELL", "TRADE"],
                    "signal": raw_intelligence_result,
                    "reason": f"Intelligence string response: {raw_intelligence_result}",
                    "confidence": 0.5,
                    "instrument": market_data.get("symbol", "NIFTY"),
                    "status": "STRING_FALLBACK"
                }
            elif isinstance(raw_intelligence_result, dict):
                intelligence_result = raw_intelligence_result
            else:
                self.logger.log("IntelligenceCheck", f"⚠️ Intelligence returned unexpected type: {type(raw_intelligence_result)}")
                intelligence_result = {
                    "allow_trade": False,
                    "reason": f"Unexpected intelligence output type: {type(raw_intelligence_result)}",
                    "confidence": 0.0,
                    "status": "TYPE_ERROR"
                }
            
            # Check if intelligence allows trade
            if not intelligence_result.get("allow_trade", False):
                no_trade_reason = intelligence_result.get("reason", "Intelligence blocked")
                self.logger.log("NoTrade", f"Blocked by intelligence: {no_trade_reason}")
                
                return {
                    "status": "NO_TRADE",
                    "reason": no_trade_reason,
                    "intelligence_result": intelligence_result,
                    "timestamp": dt.now().isoformat()
                }
            
            # 3️⃣ FUSION validates math only
            fusion_validation = self._validate_with_fusion(intelligence_result)
            
            self.logger.log("FusionValidation", 
                           f"Validation result: approved={fusion_validation.get('approved')}, "
                           f"warnings={len(fusion_validation.get('warnings', []))}")
            
            if not fusion_validation.get("approved", False):
                self.logger.log("TradeRejected", "Trade rejected by fusion validation")
                
                return {
                    "status": "REJECTED_BY_FUSION",
                    "intelligence_result": intelligence_result,
                    "validation_result": fusion_validation,
                    "timestamp": dt.now().isoformat()
                }
            
            # 4️⃣ Execute trade
            execution_result = self._execute_trade(intelligence_result, fusion_validation)
            print(f"🔍 DEBUG - Execution result type: {type(execution_result)}")
            
            # 5️⃣ Return comprehensive result (ALWAYS DICTIONARY)
            return {
                "status": "COMPLETED",
                "intelligence_decision": intelligence_result,
                "fusion_validation": fusion_validation,
                "execution_result": execution_result,
                "summary": {
                    "instrument": intelligence_result.get("instrument", "UNKNOWN"),
                    "structure": intelligence_result.get("structure", "DIRECTIONAL"),
                    "confidence": intelligence_result.get("confidence", 0),
                    "active_positions": len(self.active_positions),
                    "timestamp": dt.now().isoformat()
                }
            }
            
        except Exception as e:
            self.logger.log("EngineRun", f"❌ Critical error: {e}")
            print(f"🔍 DEBUG - Exception in run(): {e}")
            traceback.print_exc()
            return {
                "status": "ERROR",
                "reason": f"Engine error: {str(e)}",
                "timestamp": dt.now().isoformat()
            }
    
    def get_status(self) -> Dict[str, Any]:
        """Get current engine status"""
        return {
            "version": self.version,
            "mode": self.mode,
            "active_positions": len(self.active_positions),
            "total_trades": len(self.trade_history),
            "last_trade": self.trade_history[-1] if self.trade_history else None,
            "timestamp": dt.now().isoformat()
        }
    
    def clear_positions(self):
        """Clear all positions (for testing/reset)"""
        self.active_positions.clear()
        self.logger.log("EngineReset", "All positions cleared")

# ============================================================================
# ENHANCED TRADING ENGINE (BACKWARD COMPATIBLE)
# ============================================================================

class EnhancedTradingEngine(TradingEngine):
    """
    Enhanced version with additional features
    Maintains backward compatibility
    """
    
    def __init__(self, mode: str = "INTELLIGENT", **kwargs):
        super().__init__(mode=mode, **kwargs)
        
        # Additional features
        self.performance_tracker = {}
        self.risk_budget = kwargs.get("risk_budget", 100000)
        self.max_positions = kwargs.get("max_positions", 10)
        
        print(f"🚀 EnhancedTradingEngine ready | Risk Budget: ₹{self.risk_budget:,.2f}")
        self.logger.log("EnhancedInit", f"Risk budget: {self.risk_budget}, Max positions: {self.max_positions}")
    
    def run_with_analysis(self, market_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run with detailed analysis output
        """
        result = super().run(market_data)
        
        # Add analysis
        if result["status"] == "COMPLETED":
            result["analysis"] = {
                "risk_utilization": len(self.active_positions) / self.max_positions,
                "budget_remaining": self.risk_budget - sum(
                    p.get("risk_score", 0) * 1000 for p in self.active_positions
                ),
                "avg_confidence": np.mean([
                    p.get("confidence", 0) for p in self.active_positions
                ]) if self.active_positions else 0
            }
        
        return result
    
    def summarize_performance(self) -> Dict[str, Any]:
        """
        Generate performance summary
        """
        if not self.trade_history:
            return {"status": "NO_TRADES", "timestamp": dt.now().isoformat()}
        
        winning_trades = [t for t in self.trade_history 
                         if t.get("status") == "EXECUTED" and t.get("target", 0) > t.get("entry", 0)]
        
        return {
            "total_trades": len(self.trade_history),
            "winning_trades": len(winning_trades),
            "win_rate": len(winning_trades) / len(self.trade_history) if self.trade_history else 0,
            "avg_confidence": np.mean([t.get("confidence", 0) for t in self.trade_history]),
            "current_positions": len(self.active_positions),
            "total_risk_exposure": sum(
                t.get("entry", 0) * 0.02 for t in self.active_positions
            ),
            "timestamp": dt.now().isoformat()
        }

# ============================================================================
# EXECUTION PAYLOAD VALIDATOR
# ============================================================================

class ExecutionPayloadValidator:
    """
    Ensures intelligence payload follows standard structure
    """
    
    REQUIRED_FIELDS = ["allow_trade", "instrument", "confidence"]
    OPTIONAL_FIELDS = ["structure", "entry", "sl", "target", "reasoning", "risk_flags", "strikes"]
    
    @staticmethod
    def validate(payload: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate execution payload structure
        Returns (is_valid, error_messages)
        """
        errors = []
        
        # Check required fields
        for field in ExecutionPayloadValidator.REQUIRED_FIELDS:
            if field not in payload:
                errors.append(f"Missing required field: {field}")
        
        # Check allow_trade type
        if "allow_trade" in payload and not isinstance(payload["allow_trade"], bool):
            errors.append("Field 'allow_trade' must be boolean")
        
        # Check confidence range
        if "confidence" in payload:
            conf = payload["confidence"]
            if not (0 <= conf <= 100):
                errors.append(f"Confidence {conf} out of range [0, 100]")
        
        # Check instrument
        if "instrument" in payload and not payload["instrument"]:
            errors.append("Instrument cannot be empty")
        
        return len(errors) == 0, errors
    
    @staticmethod
    def format_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Format payload to standard structure
        """
        formatted = payload.copy()
        
        # Ensure timestamp
        if "timestamp" not in formatted:
            formatted["timestamp"] = dt.now().isoformat()
        
        # Ensure reasoning is list
        if "reasoning" in formatted and not isinstance(formatted["reasoning"], list):
            formatted["reasoning"] = [formatted["reasoning"]]
        
        # Ensure risk_flags is dict
        if "risk_flags" not in formatted:
            formatted["risk_flags"] = {}
        
        return formatted

# ============================================================================
# MAIN EXECUTION - INTELLIGENCE-CENTRIC
# ============================================================================

if __name__ == "__main__":
    try:
        print("\n" + "="*80)
        print("🧠 SHARPE DEEPSEEK QUANTUM AI - INTELLIGENCE-CENTRIC ENGINE")
        print("="*80)
        print("Architecture: INTELLIGENCE → DECIDES | FUSION → VALIDATES/EXECUTES")
        print("="*80)
        
        # Create engine
        engine = EnhancedTradingEngine(
            mode="INTELLIGENT",
            risk_budget=100000,
            max_positions=5
        )
        
        # Mock market data
        mock_market_data = {
            "symbol": "NIFTY",
            "closes": np.random.uniform(18000, 18500, 100).tolist(),
            "timestamp": dt.now().isoformat(),
            "volume": np.random.randint(1000000, 5000000, 100).tolist()
        }
        
        # Run engine
        result = engine.run_with_analysis(mock_market_data)
        
        # Display results
        print(f"\n📊 EXECUTION RESULTS:")
        print(f"   Status: {result.get('status')}")
        
        if result["status"] == "COMPLETED":
            trade = result["execution_result"]["trade"]
            print(f"   Instrument: {trade.get('instrument')}")
            print(f"   Structure: {trade.get('structure')}")
            print(f"   Entry: ₹{trade.get('entry'):.2f}")
            print(f"   Confidence: {trade.get('confidence'):.1f}%")
            print(f"   Risk Score: {trade.get('risk_score'):.2f}")
        
        # Performance summary
        perf = engine.summarize_performance()
        print(f"\n📈 PERFORMANCE SUMMARY:")
        print(f"   Total Trades: {perf.get('total_trades')}")
        print(f"   Win Rate: {perf.get('win_rate', 0)*100:.1f}%")
        print(f"   Active Positions: {perf.get('current_positions')}")
        
        print("\n" + "="*80)
        print("✅ INTELLIGENCE-CENTRIC ENGINE EXECUTION COMPLETED")
        print("="*80)
        
    except Exception as e:
        print(f"\n❌ CRITICAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        
        # Emergency fallback
        print("\n🆘 EMERGENCY FALLBACK MODE ACTIVATED")
        emergency_result = {
            "status": "EMERGENCY_HOLD",
            "reason": f"System error: {str(e)}",
            "timestamp": dt.now().isoformat()
        }
        print(f"Emergency result: {emergency_result}")