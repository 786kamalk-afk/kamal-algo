# src/ai/intelligence/runtime/ui_signal_bridge.py
"""
PHASE-2A: UI SIGNAL BRIDGE
READ-ONLY bridge between AI and UI
"""

import time
from datetime import datetime
from typing import Dict, Any, Optional
from threading import Lock
from collections import deque  # 🔴 ADDED
import threading  # 🔴 ADDED

class UISignalBridge:
    """
    Thread-safe bridge for AI → UI signal passing
    READ-ONLY: No execution, only visualization
    """
    
    _instance = None
    _lock = Lock()
    
    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._init()
            return cls._instance
    
    def _init(self):
        """Initialize bridge"""
        self.last_snapshot = {}
        self.snapshot_history = deque(maxlen=1000)  # 🔴 CHANGED to deque
        self.max_history = 1000  # Keep last 1000 snapshots
        
        print("\n" + "="*80)
        print("🌉 PHASE-2A: UI SIGNAL BRIDGE INITIALIZED")
        print("="*80)
        print("   📡 Mode: Live Data → AI → UI")
        print("   🔒 Execution: DISABLED (Read-Only)")
        print("   📊 Snapshot History: 1000 entries max")
        print("   ⚡ Thread-Safe: Yes")
        print("="*80)
    
    def push(self, snapshot: Dict[str, Any]):
        """
        Push AI snapshot to bridge
        Called by ScanLoop after each scan
        """
        with self._lock:
            # Add metadata
            snapshot["_bridge_timestamp"] = datetime.now().isoformat()
            snapshot["_bridge_version"] = "2A"
            
            # Store
            self.last_snapshot = snapshot
            
            # Add to history (deque auto-trims)
            self.snapshot_history.append(snapshot.copy())
            
            # Debug: print key info
            symbol = snapshot.get("symbol", "UNKNOWN")
            edge = snapshot.get("edge", 0)
            decision = snapshot.get("status", "UNKNOWN")
            live = snapshot.get("live_data", False)
            print(f"📤 UI BRIDGE: {symbol} | Edge: {edge:.3f} | Decision: {decision} | Live: {live}")
    
    def pull(self, latest_only=True) -> Dict[str, Any]:
        """
        Pull snapshot from bridge
        Called by UI to get latest AI state
        """
        with self._lock:
            if latest_only:
                return self.last_snapshot.copy()
            else:
                # Return all history
                return {
                    "latest": self.last_snapshot.copy(),
                    "history": list(self.snapshot_history.copy()),  # 🔴 CHANGED
                    "count": len(self.snapshot_history),
                    "timestamp": datetime.now().isoformat()
                }
    
    # 🔴 ADDED THIS METHOD
    def get_latest(self) -> Optional[Dict[str, Any]]:
        """
        Get latest snapshot only
        More efficient than pull() for UI polling
        """
        with self._lock:
            if not self.snapshot_history:
                return None
            return self.snapshot_history[-1].copy()
    
    # 🔴 ADDED THIS METHOD (OPTIONAL - future UI panels)
    def get_all(self) -> list:
        """
        Get all snapshots in history
        Useful for UI charts and analysis panels
        """
        with self._lock:
            return list(self.snapshot_history.copy())
    
    def get_formatted_snapshot(self) -> Dict[str, Any]:
        """Get UI-friendly formatted snapshot"""
        snapshot = self.pull()
        
        if not snapshot:
            return {
                "status": "NO_DATA", 
                "message": "Bridge empty",
                "ui_mode": "WAITING_FOR_DATA"
            }
        
        # Format for UI display
        formatted = {
            "status": "LIVE",
            "timestamp": snapshot.get("_bridge_timestamp", ""),
            "ui_mode": "PHASE_2A_LIVE",
            
            # Market Data
            "market": {
                "symbol": snapshot.get("symbol", "NIFTY"),
                "spot": snapshot.get("spot", 0),
                "open": snapshot.get("open", 0),
                "high": snapshot.get("high", 0),
                "low": snapshot.get("low", 0),
                "close": snapshot.get("close", 0),
                "volume": snapshot.get("volume", 0),
                "data_source": snapshot.get("data_source", "UNKNOWN"),
                "live": snapshot.get("live_data", False)
            },
            
            # AI Decision
            "ai_decision": {
                "status": snapshot.get("status", "NO_TRADE"),
                "edge": snapshot.get("edge", 0),
                "confidence": snapshot.get("confidence", 0),
                "hunt_mode": snapshot.get("hunt_mode", "SILENT"),
                "reason": snapshot.get("reason", "No reason"),
                "strategy": snapshot.get("strategy_type", "UNKNOWN"),
                "direction": snapshot.get("direction", "NEUTRAL"),
                "message": snapshot.get("message", "")
            },
            
            # Regime & Context
            "context": {
                "regime": snapshot.get("regime", "UNKNOWN"),
                "time": snapshot.get("timestamp", ""),
                "market_hours": snapshot.get("market_open", False),
                "days_to_expiry": snapshot.get("days_to_expiry", 7),
                "volatility": snapshot.get("volatility", 0)
            },
            
            # System Info
            "system": {
                "phase": "2A",
                "mode": "READ_ONLY",
                "execution_allowed": False,
                "live_feed": snapshot.get("live_data", False),
                "bridge_version": "2A",
                "kotak_connected": snapshot.get("data_source") == "KOTAK_NEO"
            },
            
            # UI Display Columns
            "ui_columns": [
                {"title": "Symbol", "value": snapshot.get("symbol", "NIFTY"), "type": "text"},
                {"title": "Spot", "value": f"{snapshot.get('spot', 0):.2f}", "type": "price"},
                {"title": "AI Edge", "value": f"{snapshot.get('edge', 0):.3f}", "type": "metric"},
                {"title": "Decision", "value": snapshot.get("status", "NO_TRADE"), "type": "status"},
                {"title": "Regime", "value": snapshot.get("regime", "UNKNOWN"), "type": "tag"},
                {"title": "Live", "value": "✅" if snapshot.get("live_data") else "❌", "type": "icon"}
            ]
        }
        
        # Add warning if using mock data
        if not snapshot.get("live_data"):
            formatted["warnings"] = ["Using mock data - Kotak not connected"]
        
        return formatted
    
    def clear(self):
        """Clear all snapshots (debug/emergency)"""
        with self._lock:
            self.last_snapshot = {}
            self.snapshot_history.clear()  # 🔴 CHANGED for deque
            print("🧹 UI BRIDGE: Cleared all snapshots")
    
    def status(self) -> Dict[str, Any]:
        """Get bridge status"""
        with self._lock:
            last_update = self.last_snapshot.get("_bridge_timestamp")
            if last_update:
                # Calculate seconds since last update
                try:
                    last_time = datetime.fromisoformat(last_update.replace('Z', '+00:00'))
                    seconds_ago = (datetime.now() - last_time).total_seconds()
                    freshness = f"{seconds_ago:.1f}s ago"
                except:
                    freshness = "unknown"
            else:
                freshness = "never"
            
            return {
                "initialized": True,
                "last_update": last_update,
                "freshness": freshness,
                "snapshots_stored": len(self.snapshot_history),
                "mode": "READ_ONLY",
                "phase": "2A",
                "execution_blocked": True,
                "health": "GOOD" if len(self.snapshot_history) > 0 else "EMPTY"
            }
    
    def get_recent_decisions(self, limit=20):
        """Get recent AI decisions for trend analysis"""
        with self._lock:
            # Convert deque to list for slicing
            history_list = list(self.snapshot_history)
            recent = history_list[-limit:] if history_list else []
            
            decisions = []
            for snap in recent:
                decisions.append({
                    "time": snap.get("timestamp", ""),
                    "symbol": snap.get("symbol", ""),
                    "edge": snap.get("edge", 0),
                    "decision": snap.get("status", ""),
                    "regime": snap.get("regime", "")
                })
            
            return {
                "decisions": decisions,
                "count": len(decisions),
                "time_range": f"Last {len(decisions)} scans"
            }


# Singleton instance
ui_bridge = UISignalBridge()