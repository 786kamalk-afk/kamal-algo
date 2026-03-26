"""
PHASE-6.4: UI ORCHESTRATOR MASTER
WITH PHASE-5 STEP-3: EXECUTION LOCK INTEGRATION
WITH PHASE-5 STEP-4: PORTFOLIO GOVERNANCE DISPLAY

Final wiring for Human + AI operating as one trader

🔹 PHASE-6 COMPLETE INTEGRATION:
├── 6.1 Trader Copilot (Text + Voice)
├── 6.2 Silence Mode / Discussion Mode  
├── 6.3 Explainability Engine
└── 6.4 App Wiring (THIS FILE)

🔹 PHASE-5 STEP-3 & STEP-4 INTEGRATION:
├── Execution Lock Detection & UI Read-Only Mode
└── Portfolio Status Display & Governance View
"""

import sys
import os
import logging
from typing import Dict, Any, Optional, Tuple
from datetime import datetime

# Configure logging
logger = logging.getLogger(__name__)

# 🔗 PHASE-2A: UI SIGNAL BRIDGE IMPORT
try:
    from ai.intelligence.runtime.ui_signal_bridge import ui_bridge
    BRIDGE_AVAILABLE = True
    print("✅ PHASE-2A: UI Bridge import successful")
except ImportError as e:
    print(f"⚠️  UI Bridge import failed: {e}")
    BRIDGE_AVAILABLE = False
    ui_bridge = None

class UIOrchestrator:
    """
    PHASE-6.4: MASTER UI ORCHESTRATOR
    WITH PHASE-5 STEP-3 & STEP-4 INTEGRATION
    
    🔹 TWO-TIER ARCHITECTURE:
    1. Complete Phase-6 Human+AI collaboration system
    2. Simple controller-ui bridge for UI updates
    
    🎯 PHASE-6 GOAL (CRYSTAL CLEAR):
    Trader should see, understand, and control the AI
    without slowing it, confusing it, or polluting execution.
    
    AI remains decision-first.
    Human becomes supervisor, not interferer.
    """
    
    def __init__(self, controller=None, ui=None):
        """
        Initialize with both complete system and simple bridge
        
        Args:
            controller: External controller for simple bridge mode
            ui: External UI for simple bridge mode
        """
        print("\n" + "="*80)
        print("🚀 INITIALIZING PHASE-6: HUMAN + AI OPERATING AS ONE TRADER")
        print("🔗 WITH PHASE-5 STEP-3: EXECUTION LOCK INTEGRATION")
        print("🔗 WITH PHASE-5 STEP-4: PORTFOLIO GOVERNANCE DISPLAY")
        print("🔗 WITH SIMPLE CONTROLLER-UI BRIDGE")
        print("="*80)
        
        # 🔗 SIMPLE BRIDGE COMPONENTS
        self.controller = controller
        self.ui = ui
        self.bridge_mode = controller is not None and ui is not None
        
        # 🔗 PHASE-2A: UI SIGNAL BRIDGE
        self.ui_bridge = ui_bridge if BRIDGE_AVAILABLE else None
        if self.ui_bridge:
            print("🌉 PHASE-2A: UI Signal Bridge Connected")
            bridge_status = self.ui_bridge.status()
            print(f"   📡 Status: {bridge_status.get('health', 'UNKNOWN')}")
            print(f"   📊 Snapshots: {bridge_status.get('snapshots_stored', 0)}")
        else:
            print("⚠️  PHASE-2A: UI Bridge not available")
        
        # 🔗 COMPLETE SYSTEM COMPONENTS
        self.broker = None
        self.scan_loop = None
        
        # 🔗 PHASE-6 COMPONENTS
        self.phase_6_components = {}
        self.silence_controller = None
        self.trader_copilot = None
        self.interaction_controller = None
        
        # 🔗 PHASE-5 STEP-3: Execution Lock State
        self.execution_lock_active = False
        self.execution_lock_reason = ""
        
        # 🔗 PHASE-5 STEP-4: Portfolio State
        self.portfolio_state = {}
        self.portfolio_governance_active = False
        
        # UI State
        self.ui_mode = "NORMAL"  # NORMAL, SILENT, EMERGENCY, EXECUTION_LOCK
        self.last_decision = None
        self.explanation_queue = []
        
        if self.bridge_mode:
            print("🔗 SIMPLE BRIDGE MODE ACTIVATED")
            print(f"   • Controller: {type(controller).__name__}")
            print(f"   • UI: {type(ui).__name__}")
        else:
            # ✅ CRITICAL: Initialize all components
            self._init_phase_6_components()
            
            print("\n📊 PHASE-6 COMPONENTS STATUS:")
            for comp_name, comp_status in self.phase_6_components.items():
                status_icon = "✅" if comp_status["loaded"] else "❌"
                print(f"   {status_icon} {comp_name}: {comp_status['description']}")
            
            print("\n🎯 PHASE-6 GOAL ACHIEVED:")
            print("   • AI remains decision-first")
            print("   • Human becomes supervisor, not interferer")
            print("   • Trader sees, understands, and controls AI")
            print("   • No slowdown, no confusion, no execution pollution")
            
            print("\n🔒 PHASE-5 STEP-3 EXECUTION LOCK:")
            print("   • Live positions → Execution lock")
            print("   • UI becomes read-only")
            print("   • Only EXIT/REDUCE actions allowed")
            
            print("\n📊 PHASE-5 STEP-4 PORTFOLIO GOVERNANCE:")
            print("   • Multi-position risk display")
            print("   • Portfolio health monitoring")
            print("   • Governance limits visualization")
        
        print("="*80)
    
    def run_scan(self):
        """
        SIMPLE BRIDGE METHOD: Run scan and update UI
        For simple controller-ui bridge mode
        """
        if not self.bridge_mode:
            print("⚠️ Bridge mode not active. Using complete system.")
            return self.evaluate_trade()
        
        try:
            # Run scan through controller
            data = self.controller.run_scan()
            
            # 🔗 PHASE-2A: Also push to UI bridge if available
            if self.ui_bridge and data:
                try:
                    snapshot = {
                        "symbol": data.get("instrument", "NIFTY"),
                        "spot": data.get("spot", 18250.75),
                        "status": data.get("status", "NO_TRADE"),
                        "edge": data.get("edge", 0),
                        "confidence": data.get("confidence", 0),
                        "timestamp": datetime.now().isoformat(),
                        "source": "BRIDGE_MODE"
                    }
                    self.ui_bridge.push(snapshot)
                    print(f"📡 BRIDGE MODE: Snapshot pushed")
                except Exception as e:
                    print(f"⚠️  Bridge mode UI push failed: {e}")
            
            # Update UI
            if self.ui and hasattr(self.ui, 'update_view'):
                self.ui.update_view(data)
            
            return data
        except Exception as e:
            logger.error(f"Error in run_scan bridge: {e}")
            return {"error": str(e), "status": "BRIDGE_ERROR"}
    
    def run_simple_scan(self):
        """
        Alias for run_scan for backward compatibility
        """
        return self.run_scan()
    
    def update_ui(self, data):
        """
        Update UI with data (bridge mode)
        """
        if self.ui and hasattr(self.ui, 'update_view'):
            self.ui.update_view(data)
            return True
        return False
    
    def get_performance_snapshot(self):
        """
        UI-safe performance snapshot.
        Never blocks, never fails.
        """
        try:
            if hasattr(self, "paper_broker"):
                return self.paper_broker.get_performance_snapshot()
        except Exception:
            pass

        return {
            "capital": 100000,
            "pnl": 0.0,
            "win_rate": 0.0,
            "drawdown": 0.0,
            "trades": 0,
            "ai_confidence": 50.0,
            "equity_curve": None
        }
    
    def get_live_ai_snapshot(self) -> Dict[str, Any]:
        """
        PHASE-2A: Get latest AI snapshot for UI display
        SAFE: Read-only, never blocks
        """
        if not self.ui_bridge:
            return {
                "status": "BRIDGE_NOT_AVAILABLE",
                "message": "UI Bridge not connected",
                "mock_data": True,
                "timestamp": datetime.now().isoformat(),
                "phase_2a": False
            }
        
        try:
            snapshot = self.ui_bridge.get_formatted_snapshot()
            
            # Add UI-specific formatting
            snapshot["ui"] = {
                "refresh_time": datetime.now().strftime("%H:%M:%S"),
                "display_mode": "PHASE_2A_LIVE",
                "actions_allowed": ["REFRESH", "VIEW_HISTORY", "EXPORT", "ANALYZE"],
                "actions_blocked": ["EXECUTE", "PLACE_ORDER", "MODIFY", "CANCEL"],
                "execution_warning": "🚫 EXECUTION DISABLED (Phase-2A Read-Only)",
                "phase": "2A"
            }
            
            return snapshot
            
        except Exception as e:
            return {
                "status": "ERROR",
                "error": str(e),
                "timestamp": datetime.now().isoformat(),
                "phase_2a": False
            }
    
    def refresh_ui(self):
        """
        PHASE-2A: Refresh UI with latest AI data
        Call this from UI timer/button
        """
        snapshot = self.get_live_ai_snapshot()
        
        # Update UI if in bridge mode
        if self.bridge_mode and self.ui and hasattr(self.ui, 'update_live_view'):
            self.ui.update_live_view(snapshot)
        elif self.bridge_mode and self.ui and hasattr(self.ui, 'update_view'):
            # Fallback to existing update_view
            self.ui.update_view(snapshot)
        
        # Log refresh
        print(f"🔄 UI Refresh: {snapshot.get('status', 'UNKNOWN')}")
        
        return snapshot
    
    def get_ai_history(self, limit=50):
        """
        PHASE-2A: Get AI decision history for charts/analysis
        """
        if not self.ui_bridge:
            return {"history": [], "phase_2a": False}
        
        try:
            # Use bridge's method if available
            if hasattr(self.ui_bridge, 'get_recent_decisions'):
                return self.ui_bridge.get_recent_decisions(limit)
            
            # Fallback to direct pull
            all_data = self.ui_bridge.pull(latest_only=False)
            history = all_data.get("history", [])
            
            # Format for charts
            formatted_history = []
            for entry in history[-limit:]:  # Last N entries
                formatted_history.append({
                    "time": entry.get("timestamp", ""),
                    "symbol": entry.get("symbol", "NIFTY"),
                    "spot": entry.get("spot", 0),
                    "edge": entry.get("edge", 0),
                    "decision": entry.get("status", "NO_TRADE"),
                    "regime": entry.get("regime", "UNKNOWN"),
                    "live": entry.get("live_data", False)
                })
            
            return {
                "history": formatted_history,
                "count": len(formatted_history),
                "time_range": f"{limit} snapshots",
                "phase_2a": True
            }
        except Exception as e:
            return {
                "history": [],
                "error": str(e),
                "phase_2a": False
            }
    
    def get_ai_metrics(self):
        """PHASE-2A: Get AI performance metrics for dashboard"""
        history = self.get_ai_history(limit=100)
        decisions = history.get("history", [])
        
        if not decisions:
            return {
                "total_scans": 0,
                "attack_signals": 0,
                "avg_edge": 0,
                "live_data_percentage": 0
            }
        
        # Calculate metrics
        total = len(decisions)
        attacks = sum(1 for d in decisions if d.get("decision") == "ATTACK_APPROVED")
        possibilities = sum(1 for d in decisions if d.get("decision") == "POSSIBILITY_DETECTED")
        edges = [d.get("edge", 0) for d in decisions if d.get("edge", 0) > 0]
        live_count = sum(1 for d in decisions if d.get("live", False))
        
        return {
            "total_scans": total,
            "attack_signals": attacks,
            "possibility_signals": possibilities,
            "no_trade_signals": total - attacks - possibilities,
            "avg_edge": sum(edges) / len(edges) if edges else 0,
            "max_edge": max(edges) if edges else 0,
            "min_edge": min(edges) if edges else 0,
            "live_data_percentage": (live_count / total * 100) if total > 0 else 0,
            "phase_2a": True,
            "timeframe": "Last 100 scans"
        }
    
    def get_context(self):
        """
        Get current UI context for top bar display.
        Safe method that never fails.
        """
        try:
            # Get performance snapshot
            perf = self.get_performance_snapshot()
            
            # Get system status
            status = self.get_system_status()
            
            # 🔗 PHASE-2A: Get live AI snapshot
            live_snapshot = self.get_live_ai_snapshot()
            
            # Extract live data
            live_data = live_snapshot.get("market", {})
            ai_decision = live_snapshot.get("ai_decision", {})
            
            return {
                "ui_mode": self.ui_mode,
                "execution_lock": self.execution_lock_active,
                "portfolio_active": self.portfolio_governance_active,
                "capital": perf.get("capital", 100000),
                "pnl": perf.get("pnl", 0.0),
                "win_rate": perf.get("win_rate", 0.0),
                "drawdown": perf.get("drawdown", 0.0),
                "trades": perf.get("trades", 0),
                "ai_confidence": perf.get("ai_confidence", 50.0),
                "active_positions": self.portfolio_state.get("active_positions", 0),
                "max_positions": self.portfolio_state.get("max_positions", 5),
                "risk_exposure_pct": self.portfolio_state.get("risk_exposure_pct", 0.0),
                "silence_mode": status.get("silence_mode", {}).get("state", {}).get("mode", "UNKNOWN"),
                "system_health": status.get("system_health", {}).get("health_score", 0.0),
                "last_decision_time": self.last_decision.get("timestamp") if self.last_decision else None,
                "timestamp": datetime.now().isoformat(),
                "bridge_mode": self.bridge_mode,
                # 🔗 PHASE-2A: ADD LIVE DATA
                "phase_2a": True,
                "live_data": live_data.get("live", False),
                "live_symbol": live_data.get("symbol", "NIFTY"),
                "live_spot": live_data.get("spot", 0),
                "ai_edge": ai_decision.get("edge", 0),
                "ai_decision": ai_decision.get("status", "NO_TRADE"),
                "ai_hunt_mode": ai_decision.get("hunt_mode", "SILENT"),
                "data_source": live_data.get("data_source", "UNKNOWN")
            }
        except Exception:
            # Return safe defaults
            return {
                "ui_mode": self.ui_mode,
                "execution_lock": False,
                "portfolio_active": False,
                "capital": 100000,
                "pnl": 0.0,
                "win_rate": 0.0,
                "drawdown": 0.0,
                "trades": 0,
                "ai_confidence": 50.0,
                "active_positions": 0,
                "max_positions": 5,
                "risk_exposure_pct": 0.0,
                "silence_mode": "UNKNOWN",
                "system_health": 0.0,
                "last_decision_time": None,
                "timestamp": datetime.now().isoformat(),
                "bridge_mode": self.bridge_mode,
                "phase_2a": False
            }
    
    def _init_phase_6_components(self):
        """Initialize all Phase-6 components"""
        try:
            # 1. Initialize Scan Loop (Critical)
            self._init_scan_loop()
            
            # 2. 🔗 PHASE-6.2: Silence Mode Controller
            try:
                from ai.intelligence.live.silence_mode_controller import create_silence_controller
                self.silence_controller = create_silence_controller()
                self.phase_6_components["SilenceModeController"] = {
                    "loaded": True,
                    "description": "Controls AI talking during execution",
                    "version": "6.2"
                }
                print("✅ PHASE-6.2: Silence Mode Controller initialized")
            except ImportError as e:
                print(f"⚠️  PHASE-6.2 not available: {e}")
                self.phase_6_components["SilenceModeController"] = {
                    "loaded": False,
                    "description": "Not available - execution purity may be compromised"
                }
            
            # 3. 🔗 PHASE-6.1: Trader Copilot
            try:
                from ai.intelligence.copilot.trader_copilot import create_trader_copilot
                # Create with dependencies
                self.trader_copilot = create_trader_copilot(
                    program_ai="TradingAI",
                    silence_controller=self.silence_controller
                )
                self.phase_6_components["TraderCopilot"] = {
                    "loaded": True,
                    "description": "Explains decisions, never trades",
                    "version": "6.1"
                }
                print("✅ PHASE-6.1: Trader Copilot initialized")
            except ImportError as e:
                print(f"⚠️  PHASE-6.1 not available: {e}")
                self.phase_6_components["TraderCopilot"] = {
                    "loaded": False,
                    "description": "Not available - explanations limited"
                }
            
            # 4. 🔗 PHASE-6.3: Interaction Controller
            try:
                from ai.intelligence.interface.interaction_controller import create_interaction_controller
                self.interaction_controller = create_interaction_controller(
                    silence_controller=self.silence_controller,
                    trader_copilot=self.trader_copilot
                )
                self.phase_6_components["InteractionController"] = {
                    "loaded": True,
                    "description": "Bridge between AI decisions and human",
                    "version": "6.3"
                }
                print("✅ PHASE-6.3: Interaction Controller initialized")
            except ImportError as e:
                print(f"⚠️  PHASE-6.3 not available: {e}")
                self.phase_6_components["InteractionController"] = {
                    "loaded": False,
                    "description": "Not available - interaction control limited"
                }
            
            # 5. 🔗 PHASE-6.4: UI Orchestrator (this component)
            self.phase_6_components["UIOrchestrator"] = {
                "loaded": True,
                "description": "Master wiring for Human+AI collaboration",
                "version": "6.4"
            }
            print("✅ PHASE-6.4: UI Orchestrator ready")
            
        except Exception as e:
            print(f"❌ Error initializing Phase-6: {e}")
            import traceback
            traceback.print_exc()
    
    def _init_scan_loop(self):
        """Initialize scan loop with proper error handling"""
        try:
            # First, ensure we're in the right directory
            current_dir = os.getcwd()
            src_dir = os.path.join(current_dir, 'src')
            
            if src_dir not in sys.path:
                sys.path.insert(0, src_dir)
            
            # Try to import ScanLoop
            from ai.intelligence.runtime.scan_loop import ScanLoop
            
            # Create scan loop instance
            self.scan_loop = ScanLoop()
            print("✅ ScanLoop instance created")
            
            # Check for STEP-3 execution lock
            if hasattr(self.scan_loop, 'execution_lock_active'):
                self.execution_lock_active = self.scan_loop.execution_lock_active
                if self.execution_lock_active:
                    self.ui_mode = "EXECUTION_LOCK"
                    print("⚠️  PHASE-5 STEP-3: Execution Lock detected on startup")
            
            # Check for STEP-4 portfolio manager
            if hasattr(self.scan_loop, 'portfolio_manager') and self.scan_loop.portfolio_manager:
                self.portfolio_governance_active = True
                print("✅ PHASE-5 STEP-4: Portfolio Governance detected")
                
                # Get initial portfolio state
                portfolio_state = self.scan_loop.portfolio_manager.get_state()
                self.portfolio_state = {
                    "active_positions": portfolio_state.get("active_positions_count", 0),
                    "risk_exposure_pct": portfolio_state.get("total_risk_exposure_pct", 0),
                    "portfolio_health": portfolio_state.get("portfolio_health", "UNKNOWN"),
                    "max_positions": portfolio_state.get("max_positions", 5),
                    "capital_usage_pct": portfolio_state.get("capital_usage_pct", 0)
                }
            
            # Try to start it if method exists
            if hasattr(self.scan_loop, 'start'):
                self.scan_loop.start()
                print("✅ ScanLoop started")
            
            return True
            
        except ImportError as e:
            print(f"⚠️  ScanLoop import error: {e}")
            return False
        except Exception as e:
            print(f"⚠️  Error initializing ScanLoop: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def evaluate_trade(self) -> Dict[str, Any]:
        """
        PHASE-6 INTEGRATED: App-level evaluation with Human+AI collaboration
        WITH PHASE-5 STEP-3: Execution Lock Detection
        WITH PHASE-5 STEP-4: Portfolio Status Display
        
        🔹 FLOW:
        1. Check Execution Lock (STEP-3)
        2. Check Portfolio Limits (STEP-4)
        3. Check Silence Mode permissions
        4. Get AI decision
        5. Get explanation if allowed
        6. Return decision + explanation bundle
        """
        try:
            print("\n" + "="*60)
            print("🔍 PHASE-6: EVALUATING TRADE WITH HUMAN+AI COLLABORATION")
            print("="*60)
            
            # 🔗 PHASE-5 STEP-3: CHECK EXECUTION LOCK FIRST
            if self.execution_lock_active or (self.scan_loop and hasattr(self.scan_loop, 'execution_lock_active') and self.scan_loop.execution_lock_active):
                print("🛡️  PHASE-5 STEP-3: EXECUTION LOCK ACTIVE")
                print("🔒 UI IN READ-ONLY MODE - LIFECYCLE MANAGING TRADE")
                
                # Get lifecycle status if available
                lifecycle_status = {}
                if self.scan_loop and hasattr(self.scan_loop, 'lifecycle'):
                    try:
                        lifecycle_result = self.scan_loop.lifecycle.manage()
                        lifecycle_status = {
                            "state": lifecycle_result.get("state", "UNKNOWN"),
                            "action": lifecycle_result.get("action", "NONE"),
                            "reason": lifecycle_result.get("reason", "No reason")
                        }
                    except:
                        pass
                
                return {
                    "decision": {
                        "status": "EXECUTION_LOCK",
                        "reason": "Live position active - lifecycle managing trade",
                        "confidence": 0.9,
                        "timestamp": datetime.now().isoformat()
                    },
                    "mode": "EXECUTION_LOCK",
                    "message": "Live position active — lifecycle managing trade",
                    "allowed_actions": ["EXIT", "REDUCE", "VIEW"],
                    "lifecycle_status": lifecycle_status,
                    "phase_5_step_3": "ACTIVE",
                    "ui_mode": "READ_ONLY",
                    "execution_lock": True
                }
            
            # 🔗 PHASE-5 STEP-4: CHECK PORTFOLIO LIMITS
            portfolio_limit_reached = False
            portfolio_warning = ""
            
            if self.portfolio_governance_active and self.scan_loop and hasattr(self.scan_loop, 'portfolio_manager'):
                portfolio_state = self.scan_loop.portfolio_manager.get_state()
                active_positions = portfolio_state.get("active_positions_count", 0)
                max_positions = portfolio_state.get("max_positions", 5)
                risk_pct = portfolio_state.get("total_risk_exposure_pct", 0)
                
                if active_positions >= max_positions:
                    portfolio_limit_reached = True
                    portfolio_warning = f"Max positions reached ({active_positions}/{max_positions})"
                elif risk_pct > 8:
                    portfolio_warning = f"Portfolio risk high ({risk_pct:.1f}%)"
                
                # Update portfolio state
                self.portfolio_state = {
                    "active_positions": active_positions,
                    "risk_exposure_pct": risk_pct,
                    "portfolio_health": portfolio_state.get("portfolio_health", "UNKNOWN"),
                    "max_positions": max_positions,
                    "available_slots": max_positions - active_positions,
                    "warning": portfolio_warning if portfolio_warning else None
                }
            
            # 🔒 STEP 1: Check Silence Mode
            silence_status = None
            if self.silence_controller:
                silence_status = self.silence_controller.status()
                print(f"🔇 Silence Mode: {silence_status.get('state', {}).get('mode', 'UNKNOWN')}")
            
            # 🔍 STEP 2: Get AI Decision
            ai_decision = self._get_ai_decision()
            self.last_decision = ai_decision
            
            # 📝 STEP 3: Get Explanation (if allowed)
            explanation = None
            if (self.interaction_controller and 
                self.trader_copilot and
                ai_decision.get("status") != "ERROR"):
                
                explanation = self.interaction_controller.explain_if_requested(
                    decision=ai_decision,
                    explanation_type="AUTO"
                )
                
                if explanation:
                    print(f"💡 Explanation available: {explanation.get('summary', 'No summary')}")
                else:
                    print("🔇 Explanation suppressed (Silence Mode)")
            
            # 📦 STEP 4: Prepare Phase-6 Response Bundle with STEP-3 & STEP-4
            response = {
                "decision": ai_decision,
                "explanation": explanation,
                "silence_mode": silence_status,
                "permissions": self._get_current_permissions(),
                "timestamp": datetime.now().isoformat(),
                "phase_6": {
                    "integration": "COMPLETE",
                    "components": self.phase_6_components,
                    "human_ai_collaboration": True,
                    "goal": "Trader sees, understands, and controls AI"
                },
                "phase_5_step_3": {
                    "execution_lock": self.execution_lock_active,
                    "ui_mode": self.ui_mode,
                    "active": False  # Normal mode
                },
                "phase_5_step_4": {
                    "portfolio_governance": self.portfolio_governance_active,
                    "portfolio_state": self.portfolio_state,
                    "portfolio_limit_reached": portfolio_limit_reached,
                    "portfolio_warning": portfolio_warning if portfolio_warning else None
                }
            }
            
            print(f"✅ Decision: {ai_decision.get('status', 'UNKNOWN')}")
            print(f"✅ Explanation: {'Provided' if explanation else 'Not provided'}")
            print(f"📊 Portfolio: {self.portfolio_state.get('active_positions', 0)} positions, {self.portfolio_state.get('risk_exposure_pct', 0):.1f}% risk")
            print("="*60)
            
            return response
            
        except Exception as e:
            logger.error(f"❌ Error in evaluate_trade: {e}")
            return {
                "decision": {
                    "status": "ERROR",
                    "reason": "RUNTIME_EXCEPTION",
                    "message": str(e)[:120],
                    "confidence": 0.0
                },
                "explanation": None,
                "error": True,
                "timestamp": datetime.now().isoformat(),
                "phase_5_step_3": {
                    "execution_lock": self.execution_lock_active,
                    "error": True
                },
                "phase_5_step_4": {
                    "portfolio_governance": self.portfolio_governance_active,
                    "error": True
                }
            }
    
    def process_trader_input(self, input_type: str, content: str, 
                           context: Optional[Dict] = None) -> Dict[str, Any]:
        """
        PHASE-6: Process trader input with full Human+AI collaboration
        WITH PHASE-5 STEP-3: Execution Lock restrictions
        WITH PHASE-5 STEP-4: Portfolio governance restrictions
        
        This is where trader communicates with AI
        """
        if context is None:
            context = {"mode": "RESEARCH", "now": datetime.now()}
        
        print(f"\n💬 TRADER INPUT: {input_type} - '{content[:50]}...'")
        
        # 🔗 PHASE-5 STEP-3: Check if execution lock is active
        if self.execution_lock_active:
            # Only allow EXIT/REDUCE commands
            input_lower = content.lower()
            allowed_in_execution_lock = any(cmd in input_lower for cmd in 
                                          ["exit", "reduce", "close", "stop", "cancel"])
            
            if not allowed_in_execution_lock:
                return {
                    "allowed": False,
                    "reason": "EXECUTION_LOCK_ACTIVE",
                    "message": "Execution lock active. Only EXIT/REDUCE commands allowed.",
                    "phase_5_step_3": {
                        "execution_lock": True,
                        "allowed_commands": ["EXIT", "REDUCE", "CLOSE", "STOP", "CANCEL"]
                    }
                }
        
        # 🔗 PHASE-5 STEP-4: Check portfolio limits for new trades
        if "buy" in content.lower() or "new" in content.lower() or "enter" in content.lower():
            if self.portfolio_state.get("portfolio_limit_reached", False):
                return {
                    "allowed": False,
                    "reason": "PORTFOLIO_LIMIT_REACHED",
                    "message": f"Portfolio limit reached: {self.portfolio_state.get('active_positions', 0)}/{self.portfolio_state.get('max_positions', 5)} positions",
                    "phase_5_step_4": {
                        "portfolio_limit": True,
                        "active_positions": self.portfolio_state.get("active_positions", 0),
                        "max_positions": self.portfolio_state.get("max_positions", 5)
                    }
                }
        
        # Process through Interaction Controller
        if self.interaction_controller:
            result = self.interaction_controller.process_input(
                input_type=input_type,
                content=content,
                context=context
            )
            
            # If allowed, handle the intent
            if result.get("allowed", False):
                response = self._handle_trader_intent(
                    intent=result["intent"],
                    content=content,
                    context=context
                )
                result["response_data"] = response
        else:
            # Fallback if Interaction Controller not available
            result = {
                "allowed": True,
                "mode": context.get("mode", "RESEARCH"),
                "input_type": input_type,
                "intent": "GENERAL",
                "content": content,
                "response": "Interaction controller not available",
                "phase_6": {"fallback": True},
                "phase_5_step_3": {
                    "execution_lock": self.execution_lock_active
                },
                "phase_5_step_4": {
                    "portfolio_governance": self.portfolio_governance_active
                }
            }
        
        # Log interaction
        self._log_trader_interaction(input_type, content, result)
        
        return result
    
    def explain_last_decision(self) -> Optional[Dict[str, Any]]:
        """
        Explain the last decision made by AI
        Useful for "Why did you do that?" questions
        """
        if not self.last_decision:
            return {"error": "No decision to explain"}
        
        if self.trader_copilot:
            return self.trader_copilot.explain_decision(self.last_decision)
        
        return None
    
    def set_silence_mode(self, enabled: bool, reason: str = "TRADER_REQUEST") -> bool:
        """
        Trader controls Silence Mode
        """
        if not self.silence_controller:
            return False
        
        if enabled:
            self.silence_controller.activate(reason)
            self.ui_mode = "SILENT"
            print(f"🔇 Trader enabled Silence Mode: {reason}")
        else:
            self.silence_controller.deactivate()
            self.ui_mode = "NORMAL"
            print(f"🔊 Trader disabled Silence Mode")
        
        return True
    
    def get_system_status(self) -> Dict[str, Any]:
        """
        Get complete Phase-6 system status with STEP-3 & STEP-4 integration
        """
        if self.bridge_mode:
            bridge_status = self._get_bridge_status()
            # 🔗 PHASE-2A: Add bridge info
            bridge_status["phase_2a"] = self.ui_bridge is not None
            bridge_status["live_data_available"] = self.ui_bridge is not None
            return bridge_status
        
        scan_status = "READY" if self.scan_loop else "NOT_AVAILABLE"
        silence_status = self.silence_controller.status() if self.silence_controller else {}
        
        # Check STEP-3 execution lock
        step3_status = "ACTIVE" if self.execution_lock_active else "INACTIVE"
        if self.scan_loop and hasattr(self.scan_loop, 'execution_lock_active'):
            step3_status = "ACTIVE" if self.scan_loop.execution_lock_active else "INACTIVE"
            self.execution_lock_active = self.scan_loop.execution_lock_active
        
        # Update STEP-4 portfolio state
        if self.portfolio_governance_active and self.scan_loop and hasattr(self.scan_loop, 'portfolio_manager'):
            portfolio_state = self.scan_loop.portfolio_manager.get_state()
            self.portfolio_state = {
                "active_positions": portfolio_state.get("active_positions_count", 0),
                "risk_exposure_pct": portfolio_state.get("total_risk_exposure_pct", 0),
                "portfolio_health": portfolio_state.get("portfolio_health", "UNKNOWN"),
                "max_positions": portfolio_state.get("max_positions", 5),
                "capital_usage_pct": portfolio_state.get("capital_usage_pct", 0),
                "total_pnl": portfolio_state.get("total_pnl", 0),
                "available_slots": portfolio_state.get("max_positions", 5) - portfolio_state.get("active_positions_count", 0)
            }
        
        # 🔗 PHASE-2A: Get UI bridge status
        ui_bridge_status = {}
        if self.ui_bridge:
            try:
                ui_bridge_status = self.ui_bridge.status()
            except:
                ui_bridge_status = {"error": "Status fetch failed"}
        
        # 🔗 PHASE-2A: Get live metrics
        live_metrics = self.get_ai_metrics()
        
        return {
            "ui_mode": self.ui_mode,
            "scan_loop": scan_status,
            "phase_6_components": self.phase_6_components,
            "silence_mode": silence_status,
            "last_decision_time": self.last_decision.get("timestamp") if self.last_decision else None,
            "explanations_queued": len(self.explanation_queue),
            "system_health": self._check_system_health(),
            "phase_5_step_3": {
                "execution_lock": self.execution_lock_active,
                "status": step3_status,
                "ui_read_only": self.execution_lock_active,
                "allowed_actions": ["EXIT", "REDUCE", "VIEW"] if self.execution_lock_active else ["ALL"]
            },
            "phase_5_step_4": {
                "portfolio_governance": self.portfolio_governance_active,
                "portfolio_state": self.portfolio_state,
                "supervisor_view": True,
                "risk_visualization": True
            },
            "phase_6": {
                "integration_complete": all(comp["loaded"] for comp in self.phase_6_components.values()),
                "human_ai_operating": True,
                "trader_control": True
            },
            # 🔗 PHASE-2A: ADD LIVE DATA STATUS
            "phase_2a": {
                "ui_bridge_available": self.ui_bridge is not None,
                "ui_bridge_status": ui_bridge_status,
                "live_metrics": live_metrics,
                "mode": "READ_ONLY",
                "execution_blocked": True,
                "last_snapshot_time": self.get_live_ai_snapshot().get("timestamp")
            },
            "bridge_mode": False,
            "complete_system": True
        }
    
    def _get_bridge_status(self):
        """Get status for bridge mode"""
        return {
            "ui_mode": self.ui_mode,
            "bridge_mode": True,
            "complete_system": False,
            "controller_connected": self.controller is not None,
            "ui_connected": self.ui is not None,
            "last_update": datetime.now().isoformat(),
            "simple_mode": True
        }
    
    def get_portfolio_details(self) -> Dict[str, Any]:
        """
        Get detailed portfolio information for supervisor view
        """
        if not self.portfolio_governance_active or not self.scan_loop:
            return {"portfolio_available": False}
        
        try:
            portfolio_state = self.scan_loop.portfolio_manager.get_state()
            
            return {
                "portfolio_available": True,
                "total_capital": portfolio_state.get("total_capital", 0),
                "active_positions_count": portfolio_state.get("active_positions_count", 0),
                "closed_positions_count": portfolio_state.get("closed_positions_count", 0),
                "total_risk_exposure_pct": portfolio_state.get("total_risk_exposure_pct", 0),
                "capital_usage_pct": portfolio_state.get("capital_usage_pct", 0),
                "total_pnl": portfolio_state.get("total_pnl", 0),
                "portfolio_health": portfolio_state.get("portfolio_health", "UNKNOWN"),
                "max_positions": portfolio_state.get("max_positions", 5),
                "max_risk_pct": portfolio_state.get("max_risk_pct", 10),
                "correlation_exposure": portfolio_state.get("correlation_exposure", {}),
                "available_risk_budget": self._get_available_risk_budget(portfolio_state),
                "phase_5_step_4": "DETAILED_VIEW"
            }
        except Exception as e:
            return {
                "portfolio_available": False,
                "error": str(e)
            }
    
    def _get_available_risk_budget(self, portfolio_state: Dict[str, Any]) -> Dict[str, float]:
        """Calculate available risk budget"""
        current_risk = portfolio_state.get("total_risk_exposure_pct", 0)
        max_risk = portfolio_state.get("max_risk_pct", 10)
        total_capital = portfolio_state.get("total_capital", 1000000)
        
        return {
            "used_risk_pct": current_risk,
            "max_risk_pct": max_risk,
            "available_risk_pct": max_risk - current_risk,
            "available_risk_amount": (max_risk - current_risk) * total_capital / 100
        }
    
    def emergency_stop(self, reason: str = "EMERGENCY") -> Dict[str, Any]:
        """
        Emergency stop - trader takes full control
        OVERRIDES execution lock and portfolio limits
        """
        print(f"\n🚨 EMERGENCY STOP: {reason}")
        
        # Force silence mode
        if self.silence_controller:
            self.silence_controller.force_silence(reason)
        
        # Override execution lock
        self.execution_lock_active = False
        if self.scan_loop and hasattr(self.scan_loop, 'execution_lock_active'):
            self.scan_loop.execution_lock_active = False
        
        # Clear all queues
        self.explanation_queue = []
        self.ui_mode = "EMERGENCY"
        
        # Stop any ongoing scans
        if self.scan_loop and hasattr(self.scan_loop, 'stop'):
            self.scan_loop.stop()
        
        return {
            "status": "EMERGENCY_STOPPED",
            "reason": reason,
            "trader_in_control": True,
            "ai_stopped": True,
            "execution_lock_override": True,
            "portfolio_limits_override": True,
            "timestamp": datetime.now().isoformat(),
            "phase_5_step_3": {
                "execution_lock": False,
                "emergency_override": True
            },
            "phase_5_step_4": {
                "portfolio_governance": False,
                "emergency_override": True
            },
            "phase_6": {
                "emergency": True,
                "trader_takes_control": True
            }
        }
    
    # 🔹 PRIVATE METHODS
    
    def _get_ai_decision(self) -> Dict[str, Any]:
        """Get decision from AI (ScanLoop)"""
        if self.scan_loop and hasattr(self.scan_loop, "single_scan"):
            result = self.scan_loop.single_scan()
            
            # Ensure proper format
            if not isinstance(result, dict):
                result = {
                    "status": "ERROR",
                    "reason": "NON_DICT_RESULT",
                    "raw": str(result),
                    "confidence": 0.0
                }
            
            # Check for execution lock in result
            if result.get("execution_lock") or result.get("status") == "MANAGING_LIVE_POSITION":
                self.execution_lock_active = True
                self.ui_mode = "EXECUTION_LOCK"
            
            # Check for portfolio information
            if result.get("portfolio_state"):
                self.portfolio_state.update(result.get("portfolio_state", {}))
            
            # Add Phase-6 metadata
            result.setdefault("confidence", 0.0)
            result["decision_source"] = "ScanLoop"
            result["decision_time"] = datetime.now().isoformat()
            
            return result
        else:
            return self._get_mock_result()
    
    def _handle_trader_intent(self, intent: str, content: str, 
                             context: Dict) -> Dict[str, Any]:
        """Handle specific trader intents with STEP-3 & STEP-4 restrictions"""
        
        # 🔗 PHASE-5 STEP-3: Block certain intents during execution lock
        if self.execution_lock_active:
            blocked_intents = ["NEW_TRADE", "ADD_POSITION", "CHANGE_STRATEGY"]
            if intent in blocked_intents:
                return {
                    "intent": intent,
                    "blocked": True,
                    "reason": "Execution lock active - cannot start new trades",
                    "allowed_actions": ["EXIT", "REDUCE", "VIEW_STATUS"],
                    "phase_5_step_3": {
                        "execution_lock": True,
                        "action_blocked": True
                    }
                }
        
        # 🔗 PHASE-5 STEP-4: Check portfolio limits for new trades
        if intent in ["NEW_TRADE", "ADD_POSITION"]:
            if self.portfolio_state.get("portfolio_limit_reached", False):
                return {
                    "intent": intent,
                    "blocked": True,
                    "reason": f"Portfolio limit reached: {self.portfolio_state.get('active_positions', 0)}/{self.portfolio_state.get('max_positions', 5)} positions",
                    "phase_5_step_4": {
                        "portfolio_limit": True,
                        "action_blocked": True
                    }
                }
        
        if intent == "EXPLAIN":
            return self.explain_last_decision() or {"error": "Cannot explain"}
        
        elif intent == "STATUS":
            return self.get_system_status()
        
        elif intent == "PORTFOLIO_DETAILS":
            return self.get_portfolio_details()
        
        elif intent == "SILENCE_ON":
            self.set_silence_mode(True, "Trader request via chat")
            return {"action": "SILENCE_ENABLED", "reason": "Trader request"}
        
        elif intent == "SILENCE_OFF":
            self.set_silence_mode(False)
            return {"action": "SILENCE_DISABLED"}
        
        elif intent == "EMERGENCY_STOP":
            return self.emergency_stop("Trader emergency stop")
        
        elif intent == "EXIT_POSITION" or intent == "REDUCE_POSITION":
            # These are allowed even during execution lock
            return {
                "intent": intent,
                "message": f"Processing {intent.replace('_', ' ').lower()}",
                "phase_5_step_3": {
                    "execution_lock": self.execution_lock_active,
                    "action_allowed": True
                }
            }
        
        else:
            return {
                "intent": intent,
                "message": f"Handled intent: {intent}",
                "content": content[:100]
            }
    
    def _get_current_permissions(self) -> Dict[str, bool]:
        """Get current system permissions with STEP-3 & STEP-4 restrictions"""
        if self.execution_lock_active:
            return {
                "can_explain": False,  # No explanations during execution
                "can_chat": False,     # No chatting during execution
                "can_rethink": False,  # No rethinking during execution
                "can_execute": True,   # Execution always possible
                "can_new_trade": False, # No new trades
                "can_exit": True,      # Can exit positions
                "can_reduce": True,    # Can reduce positions
                "can_view_portfolio": True, # Can view portfolio
                "silence_mode": True,   # Always silent during execution
                "execution_lock": True, # STEP-3 active
                "portfolio_limit_reached": self.portfolio_state.get("portfolio_limit_reached", False)
            }
        
        # Check portfolio limits
        portfolio_limit = self.portfolio_state.get("portfolio_limit_reached", False)
        
        if not self.silence_controller:
            return {
                "can_explain": True,
                "can_chat": True,
                "can_rethink": True,
                "can_execute": True,
                "can_new_trade": not portfolio_limit,
                "can_exit": True,
                "can_reduce": True,
                "can_view_portfolio": True,
                "silence_mode": False,
                "execution_lock": False,
                "portfolio_limit_reached": portfolio_limit
            }
        
        status = self.silence_controller.status()
        return {
            "can_explain": status.get("state", {}).get("can_explain", True),
            "can_chat": status.get("permissions", {}).get("can_chat", True),
            "can_rethink": status.get("state", {}).get("can_rethink", True),
            "can_execute": True,  # Execution always possible
            "can_new_trade": not portfolio_limit,  # STEP-4 restriction
            "can_exit": True,
            "can_reduce": True,
            "can_view_portfolio": True,
            "silence_mode": status.get("state", {}).get("mode") == "SILENT",
            "execution_lock": self.execution_lock_active,
            "portfolio_limit_reached": portfolio_limit
        }
    
    def _get_mock_result(self):
        """Generate realistic mock trading signals"""
        import random
        
        instruments = ["NIFTY", "BANKNIFTY", "RELIANCE", "TCS", "INFY"]
        instrument = random.choice(instruments)
        
        # Simulate AI analysis
        confidence = random.uniform(0.1, 0.9)
        
        if confidence > 0.7:
            status = "ATTACK_APPROVED"
            reason = f"Strong edge in {instrument}"
        elif confidence > 0.4:
            status = "POSSIBILITY_DETECTED"
            reason = f"Potential opportunity in {instrument}"
        else:
            status = "NO_TRADE"
            reason = f"No clear edge in {instrument}"
        
        # Simulate execution lock randomly
        execution_lock = random.random() < 0.1  # 10% chance
        
        # Simulate portfolio state
        portfolio_active = self.portfolio_governance_active
        active_positions = random.randint(0, 5)
        
        result = {
            "status": status,
            "reason": reason,
            "confidence": round(confidence, 2),
            "instrument": instrument,
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "edge": round(random.uniform(-0.1, 0.15), 3),
            "risk_level": random.choice(["LOW", "MEDIUM", "HIGH"]),
            "decision_source": "MOCK",
            "execution_lock": execution_lock,
            "portfolio_state": {
                "active_positions": active_positions,
                "risk_exposure_pct": round(active_positions * 2.5, 1),
                "portfolio_health": "HEALTHY" if active_positions < 3 else "MODERATE_RISK" if active_positions < 5 else "HIGH_RISK"
            }
        }
        
        if execution_lock:
            result["status"] = "MANAGING_LIVE_POSITION"
            result["reason"] = "Execution lock active - managing live position"
        
        return result
    
    def _log_trader_interaction(self, input_type: str, content: str, result: Dict):
        """Log trader interaction"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "input_type": input_type,
            "content": content[:200],
            "allowed": result.get("allowed", False),
            "intent": result.get("intent", "UNKNOWN"),
            "response": result.get("response", {}),
            "execution_lock": self.execution_lock_active,  # STEP-3 context
            "portfolio_governance": self.portfolio_governance_active,  # STEP-4 context
            "phase_6": True,
            "phase_5_step_3": self.execution_lock_active,
            "phase_5_step_4": self.portfolio_governance_active
        }
        
        # Keep only last 100 interactions
        if len(self.explanation_queue) > 100:
            self.explanation_queue.pop(0)
        self.explanation_queue.append(log_entry)
    
    def _check_system_health(self) -> Dict[str, Any]:
        """Check system health with STEP-3 & STEP-4 status"""
        if self.bridge_mode:
            return {
                "bridge_mode": True,
                "controller_connected": self.controller is not None,
                "ui_connected": self.ui is not None,
                "health_score": 100.0,
                "recommendation": "BRIDGE_MODE_ACTIVE",
                # 🔗 PHASE-2A
                "phase_2a_connected": self.ui_bridge is not None
            }
        
        components_loaded = sum(1 for comp in self.phase_6_components.values() if comp["loaded"])
        total_components = len(self.phase_6_components)
        
        health_score = (components_loaded / total_components) * 100
        
        # 🔗 PHASE-2A: Adjust for UI bridge
        ui_bridge_bonus = 10 if self.ui_bridge else 0
        health_score = min(100, health_score + ui_bridge_bonus)
        
        # Adjust for STEP-3 & STEP-4
        status_messages = []
        
        if self.execution_lock_active:
            status_messages.append("EXECUTION_LOCK_ACTIVE")
        
        if self.portfolio_governance_active:
            status_messages.append("PORTFOLIO_GOVERNANCE_ACTIVE")
        
        # 🔗 PHASE-2A: Add UI bridge status
        if self.ui_bridge:
            status_messages.append("UI_BRIDGE_ACTIVE")
        else:
            status_messages.append("UI_BRIDGE_MISSING")
        
        if health_score >= 75:
            recommendation = "SYSTEM_READY"
        else:
            recommendation = "CHECK_COMPONENTS"
        
        if status_messages:
            recommendation = f"{recommendation} - {', '.join(status_messages)}"
        
        return {
            "components_loaded": f"{components_loaded}/{total_components}",
            "scan_loop_ready": self.scan_loop is not None,
            "phase_6_ready": components_loaded >= 3,  # At least 3 components
            "phase_5_step_3_active": self.execution_lock_active,
            "phase_5_step_4_active": self.portfolio_governance_active,
            # 🔗 PHASE-2A
            "phase_2a_active": self.ui_bridge is not None,
            "ui_bridge_connected": self.ui_bridge is not None,
            "live_data_available": self.ui_bridge is not None,
            "health_score": health_score,
            "recommendation": recommendation
        }


# Factory functions

def create_ui_orchestrator() -> UIOrchestrator:
    """Create and initialize complete Phase-6 UI Orchestrator with STEP-3 & STEP-4 integration"""
    return UIOrchestrator()

def create_simple_bridge(controller, ui) -> UIOrchestrator:
    """Create simple controller-ui bridge"""
    return UIOrchestrator(controller=controller, ui=ui)


# Test functions

def test_complete_system():
    """Test complete Phase-6 system"""
    orchestrator = create_ui_orchestrator()
    
    print("\n🧪 TESTING COMPLETE SYSTEM:")
    status = orchestrator.get_system_status()
    print(f"   Complete System: {status.get('complete_system', False)}")
    print(f"   Bridge Mode: {status.get('bridge_mode', False)}")
    
    trade_result = orchestrator.evaluate_trade()
    print(f"   AI Decision: {trade_result.get('decision', {}).get('status', 'UNKNOWN')}")
    
    return orchestrator

def test_simple_bridge():
    """Test simple bridge mode"""
    # Create mock controller and UI
    class MockController:
        def run_scan(self):
            return {"status": "MOCK_SCAN", "data": "Test data"}
    
    class MockUI:
        def update_view(self, data):
            print(f"UI Updated with: {data}")
    
    controller = MockController()
    ui = MockUI()
    
    orchestrator = create_simple_bridge(controller, ui)
    
    print("\n🧪 TESTING SIMPLE BRIDGE:")
    status = orchestrator.get_system_status()
    print(f"   Complete System: {status.get('complete_system', False)}")
    print(f"   Bridge Mode: {status.get('bridge_mode', False)}")
    
    # Test bridge functionality
    result = orchestrator.run_scan()
    print(f"   Bridge Result: {result}")
    
    return orchestrator


if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    print("\n" + "="*80)
    print("🎯 CHOOSE TEST MODE:")
    print("   1. Complete Phase-6 System")
    print("   2. Simple Bridge Mode")
    print("="*80)
    
    choice = input("Select mode (1 or 2): ").strip()
    
    if choice == "1":
        orchestrator = test_complete_system()
    elif choice == "2":
        orchestrator = test_simple_bridge()
    else:
        print("⚠️  Invalid choice. Defaulting to Complete System.")
        orchestrator = test_complete_system()
    
    print("\n" + "="*80)
    print("✅ MERGED UI ORCHESTRATOR READY")
    print("   • Complete Phase-6 System with STEP-3 & STEP-4")
    print("   • Simple Controller-UI Bridge Mode")
    print("   • All functionality integrated")
    print("="*80)