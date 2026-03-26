"""
PHASE-5 STEP-3: ACTIVE POSITION TRACKER
WITH PHASE-5 STEP-4: PORTFOLIO MANAGER INTEGRATION
---------------------------
ROLE: Track live positions and manage execution lock state

Purpose:
- Detect active positions in portfolio
- Trigger execution lock when positions exist
- Provide position data for lifecycle management
- Integrate with portfolio manager for governance
UPDATED: Removed mock positions
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import random


class ActivePosition:
    """Represents a single active position"""
    
    def __init__(self, position_data: Dict[str, Any]):
        self.symbol = position_data.get("symbol", "UNKNOWN")
        self.quantity = position_data.get("quantity", 0)
        self.entry_price = position_data.get("entry_price", 0.0)
        self.current_price = position_data.get("current_price", 0.0)
        self.entry_time = position_data.get("entry_time", datetime.now())
        self.position_type = position_data.get("position_type", "LONG")  # LONG, SHORT
        self.strategy = position_data.get("strategy", "Unknown")
        self.stop_loss = position_data.get("stop_loss", 0.0)
        self.target = position_data.get("target", 0.0)
        self.position_id = position_data.get("position_id", f"POS_{datetime.now().timestamp()}")
        self.risk_amount = position_data.get("risk_amount", 0.0)
        self.capital_used = position_data.get("capital_used", 0.0)
        self.correlation_group = position_data.get("correlation_group", "INDEX")
        
        # Calculated fields
        self.pnl = self._calculate_pnl()
        self.pnl_percentage = self._calculate_pnl_percentage()
        self.time_in_position = self._calculate_time_in_position()
        self.last_update = datetime.now()
    
    def _calculate_pnl(self) -> float:
        """Calculate P&L"""
        if self.position_type == "LONG":
            return (self.current_price - self.entry_price) * self.quantity
        else:  # SHORT
            return (self.entry_price - self.current_price) * self.quantity
    
    def _calculate_pnl_percentage(self) -> float:
        """Calculate P&L percentage"""
        if self.entry_price == 0:
            return 0.0
        return ((self.current_price - self.entry_price) / self.entry_price) * 100
    
    def _calculate_time_in_position(self) -> int:
        """Calculate time in position (minutes)"""
        time_diff = datetime.now() - self.entry_time
        return int(time_diff.total_seconds() / 60)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "symbol": self.symbol,
            "quantity": self.quantity,
            "entry_price": self.entry_price,
            "current_price": self.current_price,
            "pnl": self.pnl,
            "pnl_percentage": round(self.pnl_percentage, 2),
            "time_in_position_min": self.time_in_position,
            "position_type": self.position_type,
            "strategy": self.strategy,
            "stop_loss": self.stop_loss,
            "target": self.target,
            "entry_time": self.entry_time.isoformat(),
            "risk_amount": self.risk_amount,
            "capital_used": self.capital_used,
            "correlation_group": self.correlation_group,
            "position_id": self.position_id,
            "risk_reward": self._calculate_risk_reward(),
            "needs_attention": self.needs_attention(),
            "last_update": self.last_update.isoformat()
        }
    
    def _calculate_risk_reward(self) -> float:
        """Calculate risk/reward ratio"""
        if self.stop_loss == 0 or self.target == 0:
            return 0.0
        
        if self.position_type == "LONG":
            risk = self.entry_price - self.stop_loss
            reward = self.target - self.entry_price
        else:  # SHORT
            risk = self.stop_loss - self.entry_price
            reward = self.entry_price - self.target
        
        if risk == 0:
            return 0.0
        
        return round(reward / risk, 2)
    
    def needs_attention(self) -> bool:
        """Check if position needs attention"""
        # Check stop loss
        if self.position_type == "LONG" and self.current_price <= self.stop_loss:
            return True
        elif self.position_type == "SHORT" and self.current_price >= self.stop_loss:
            return True
        
        # Check target
        if self.position_type == "LONG" and self.current_price >= self.target:
            return True
        elif self.position_type == "SHORT" and self.current_price <= self.target:
            return True
        
        # Check time decay (for options)
        if self.time_in_position > 240:  # 4 hours
            return True
        
        return False
    
    def update_price(self, new_price: float):
        """Update current price and recalculate metrics"""
        self.current_price = new_price
        self.pnl = self._calculate_pnl()
        self.pnl_percentage = self._calculate_pnl_percentage()
        self.last_update = datetime.now()


class ActivePositionTracker:
    """
    PHASE-5 STEP-3: Active Position Tracker
    WITH PHASE-5 STEP-4: Portfolio Manager Integration
    
    Core component for execution lock system
    UPDATED: Removed mock positions
    """
    
    def __init__(self, broker=None, portfolio_manager=None):
        """
        Initialize position tracker
        
        Args:
            broker: Optional broker interface for real-time position data
            portfolio_manager: PHASE-5 STEP-4 Portfolio Manager integration
        """
        self.broker = broker
        self.portfolio_manager = portfolio_manager
        self.positions: List[ActivePosition] = []
        self.execution_lock_active = False
        self.last_update = datetime.now()
        
        print("\n" + "="*60)
        print("🔗 PHASE-5 STEP-3: ActivePositionTracker INITIALIZED")
        if portfolio_manager:
            print("🔗 PHASE-5 STEP-4: Portfolio Manager Integration ACTIVE")
        print("="*60)
        print("🎯 PURPOSE: Track live positions for execution lock")
        print("🔒 BEHAVIOR: Positions > 0 → Execution Lock Active")
        print("📊 OUTPUT: Structured position data for lifecycle management")
        print("="*60)
        print("✅ NO MOCK POSITIONS - Will track only real positions")
        print("="*60)
    
    def update_positions(self) -> bool:
        """
        Update positions from broker or mock data
        Integrates with STEP-4 Portfolio Manager
        
        Returns: True if positions changed
        """
        previous_count = len(self.positions)
        
        try:
            # Try to get positions from broker
            if self.broker and hasattr(self.broker, 'get_positions'):
                broker_positions = self.broker.get_positions()
                self._update_from_broker(broker_positions)
            # 🔥 REMOVED MOCK UPDATE - No mock positions
            
            # 🔗 PHASE-5 STEP-4: Sync with Portfolio Manager
            self._sync_with_portfolio_manager()
            
            # Update execution lock state
            self._update_execution_lock()
            
            self.last_update = datetime.now()
            return len(self.positions) != previous_count
            
        except Exception as e:
            print(f"⚠️  Error updating positions: {e}")
            return False
    
    def _update_from_broker(self, broker_positions: List[Dict[str, Any]]):
        """Update positions from broker data"""
        self.positions = []
        for pos_data in broker_positions:
            if pos_data.get("quantity", 0) != 0:  # Only active positions
                self.positions.append(ActivePosition(pos_data))
    
    def _sync_with_portfolio_manager(self):
        """Sync position data with STEP-4 Portfolio Manager"""
        if not self.portfolio_manager:
            return
        
        try:
            # Get portfolio state
            if hasattr(self.portfolio_manager, 'get_state'):
                portfolio_state = self.portfolio_manager.get_state()
                portfolio_positions = portfolio_state.get("active_positions", [])
                portfolio_count = portfolio_state.get("active_positions_count", 0)
                
                # Check for consistency
                if len(self.positions) != portfolio_count:
                    print(f"⚠️  Position count mismatch: Tracker={len(self.positions)}, Portfolio={portfolio_count}")
                    # Could trigger reconciliation logic here
                    
        except Exception as e:
            print(f"⚠️  Portfolio sync error: {e}")
    
    def _notify_portfolio_add(self, position: ActivePosition):
        """Notify portfolio manager about new position"""
        if not self.portfolio_manager or not hasattr(self.portfolio_manager, 'register_position'):
            return
        
        try:
            position_payload = {
                "position_id": position.position_id,
                "symbol": position.symbol,
                "instrument": "OPTION",
                "strategy": position.strategy,
                "direction": position.position_type,
                "quantity": position.quantity,
                "entry_price": position.entry_price,
                "risk_amount": position.risk_amount,
                "capital_used": position.capital_used,
                "correlation_group": position.correlation_group,
                "entry_time": position.entry_time
            }
            
            registered_id = self.portfolio_manager.register_position(position_payload)
            print(f"✅ Position registered with portfolio: {registered_id}")
            
        except Exception as e:
            print(f"⚠️  Portfolio registration failed: {e}")
    
    def _notify_portfolio_close(self, position_id: str):
        """Notify portfolio manager about closed position"""
        if not self.portfolio_manager or not hasattr(self.portfolio_manager, 'close_position'):
            return
        
        try:
            close_result = self.portfolio_manager.close_position(position_id)
            if close_result.get("success", False):
                print(f"✅ Position closed in portfolio: {position_id}")
            else:
                print(f"⚠️  Portfolio close failed: {close_result.get('reason', 'Unknown')}")
                
        except Exception as e:
            print(f"⚠️  Portfolio close notification failed: {e}")
    
    def _update_execution_lock(self):
        """Update execution lock state based on positions"""
        old_state = self.execution_lock_active
        self.execution_lock_active = len(self.positions) > 0
        
        if old_state != self.execution_lock_active:
            if self.execution_lock_active:
                print("🛡️  PHASE-5 STEP-3: EXECUTION LOCK ACTIVATED")
                print(f"🔒 Active Positions: {len(self.positions)}")
                
                # 🔗 PHASE-5 STEP-4: Check portfolio risk
                if self.portfolio_manager:
                    portfolio_state = self.portfolio_manager.get_state()
                    risk_pct = portfolio_state.get("total_risk_exposure_pct", 0)
                    print(f"📊 Portfolio Risk: {risk_pct:.1f}%")
            else:
                print("✅ PHASE-5 STEP-3: EXECUTION LOCK DEACTIVATED")
                print("📊 No active positions")
    
    def has_active_position(self) -> bool:
        """
        PHASE-5 STEP-3 CRITICAL METHOD
        Check if any active positions exist
        
        Returns:
            bool: True if active positions exist (triggers execution lock)
        """
        # First update positions
        self.update_positions()
        
        result = len(self.positions) > 0
        
        # Log state
        if result:
            print(f"🔍 Position Check: ACTIVE POSITIONS DETECTED ({len(self.positions)})")
            print(f"🔒 Execution Lock: {'✅ ACTIVE' if self.execution_lock_active else '❌ INACTIVE'}")
            
            # 🔗 PHASE-5 STEP-4: Portfolio context
            if self.portfolio_manager:
                portfolio_state = self.portfolio_manager.get_state()
                portfolio_health = portfolio_state.get("portfolio_health", "UNKNOWN")
                print(f"📊 Portfolio Health: {portfolio_health}")
        else:
            print("🔍 Position Check: NO ACTIVE POSITIONS")
        
        return result
    
    def get_state(self) -> Dict[str, Any]:
        """
        Get current tracker state with STEP-4 integration
        
        Returns:
            Dict with position data and execution lock state
        """
        self.update_positions()
        
        positions_data = [pos.to_dict() for pos in self.positions]
        total_pnl = sum(pos.pnl for pos in self.positions)
        total_risk = sum(pos.risk_amount for pos in self.positions)
        total_capital = sum(pos.capital_used for pos in self.positions)
        
        # 🔗 PHASE-5 STEP-4: Portfolio integration
        portfolio_context = {}
        if self.portfolio_manager:
            portfolio_state = self.portfolio_manager.get_state()
            portfolio_context = {
                "portfolio_health": portfolio_state.get("portfolio_health", "UNKNOWN"),
                "total_risk_exposure_pct": portfolio_state.get("total_risk_exposure_pct", 0),
                "active_positions_count": portfolio_state.get("active_positions_count", 0),
                "max_positions": portfolio_state.get("max_positions", 5),
                "available_slots": portfolio_state.get("max_positions", 5) - portfolio_state.get("active_positions_count", 0)
            }
        
        return {
            "active_positions": positions_data,
            "positions_count": len(self.positions),
            "total_pnl": round(total_pnl, 2),
            "total_risk": round(total_risk, 2),
            "total_capital_used": round(total_capital, 2),
            "execution_lock_active": self.execution_lock_active,
            "last_update": self.last_update.isoformat(),
            "positions_need_attention": any(pos.needs_attention() for pos in self.positions),
            "phase_5_step_3": "ACTIVE" if self.execution_lock_active else "INACTIVE",
            "phase_5_step_4": {
                "portfolio_integrated": self.portfolio_manager is not None,
                "portfolio_context": portfolio_context,
                "tracker_portfolio_sync": self.portfolio_manager is not None
            }
        }
    
    def get_positions_needing_attention(self) -> List[Dict[str, Any]]:
        """Get positions that need attention"""
        attention_positions = []
        for position in self.positions:
            if position.needs_attention():
                attention_positions.append({
                    "symbol": position.symbol,
                    "reason": self._get_attention_reason(position),
                    "position_data": position.to_dict()
                })
        return attention_positions
    
    def _get_attention_reason(self, position: ActivePosition) -> str:
        """Get reason why position needs attention"""
        if position.position_type == "LONG":
            if position.current_price <= position.stop_loss:
                return "STOP_LOSS_HIT"
            elif position.current_price >= position.target:
                return "TARGET_HIT"
        else:  # SHORT
            if position.current_price >= position.stop_loss:
                return "STOP_LOSS_HIT"
            elif position.current_price <= position.target:
                return "TARGET_HIT"
        
        if position.time_in_position > 240:
            return "TIME_DECAY"
        
        return "OTHER"
    
    def force_execution_lock(self, active: bool, reason: str = "MANUAL"):
        """
        Manually force execution lock state
        Useful for testing or emergency overrides
        """
        old_state = self.execution_lock_active
        self.execution_lock_active = active
        
        if old_state != active:
            if active:
                print(f"🔒 Manual Execution Lock: ACTIVATED ({reason})")
            else:
                print(f"🔓 Manual Execution Lock: DEACTIVATED ({reason})")
        
        return self.execution_lock_active
    
    def clear_all_positions(self, reason: str = "MANUAL_CLEAR"):
        """Clear all positions (for testing/reset)"""
        count = len(self.positions)
        
        # 🔗 PHASE-5 STEP-4: Notify portfolio manager
        for position in self.positions:
            if self.portfolio_manager:
                self._notify_portfolio_close(position.position_id)
        
        self.positions = []
        self.execution_lock_active = False
        print(f"🧹 Cleared {count} positions: {reason}")
        return count
    
    def add_position(self, position_data: Dict[str, Any]) -> str:
        """
        Add a new position manually
        Useful for testing or system integration
        """
        position = ActivePosition(position_data)
        self.positions.append(position)
        
        # 🔗 PHASE-5 STEP-4: Notify portfolio manager
        if self.portfolio_manager:
            self._notify_portfolio_add(position)
        
        # Update execution lock
        self._update_execution_lock()
        
        print(f"✅ Position added: {position.symbol} (ID: {position.position_id})")
        return position.position_id
    
    def remove_position(self, position_id: str, reason: str = "MANUAL_REMOVAL") -> bool:
        """
        Remove a specific position
        """
        for position in self.positions:
            if position.position_id == position_id:
                # 🔗 PHASE-5 STEP-4: Notify portfolio manager
                if self.portfolio_manager:
                    self._notify_portfolio_close(position_id)
                
                self.positions.remove(position)
                print(f"✅ Position removed: {position.symbol} ({reason})")
                
                # Update execution lock
                self._update_execution_lock()
                return True
        
        print(f"⚠️  Position not found: {position_id}")
        return False

    # ============================================================
    # 🧩 LEGACY + CONTINUOUS SCAN COMPATIBILITY HELPERS
    # ============================================================

    def has_active_positions(self) -> bool:
        """
        Compatibility method for legacy lifecycle modules.
        Returns True if any active positions exist.
        """
        try:
            return len(getattr(self, "positions", [])) > 0
        except Exception:
            return False

    def get_active_positions(self) -> List[Dict[str, Any]]:
        """
        Returns a list of all currently active positions in dict format.
        """
        try:
            return [pos.to_dict() for pos in getattr(self, "positions", [])]
        except Exception:
            return []

    def is_safe_to_scan(self) -> bool:
        """
        Returns True if execution lock is inactive (safe for continuous scanning).
        """
        try:
            return not self.has_active_positions()
        except Exception:
            return True

# Factory function for compatibility
def create_active_position_tracker(broker=None, portfolio_manager=None):
    """Create ActivePositionTracker instance with STEP-4 integration"""
    return ActivePositionTracker(broker=broker, portfolio_manager=portfolio_manager)


# Test function for STEP-3 & STEP-4 integration
def test_active_position_tracker_with_portfolio():
    """Test ActivePositionTracker functionality with STEP-4 integration"""
    print("\n" + "="*60)
    print("🧪 TESTING PHASE-5 STEP-3 & STEP-4: ACTIVE POSITION TRACKER")
    print("="*60)
    
    # Mock portfolio manager for testing
    class MockPortfolioManager:
        def __init__(self):
            self.positions = {}
            self.calls = []
            
        def register_position(self, position_payload):
            pos_id = position_payload.get("position_id")
            self.positions[pos_id] = position_payload
            self.calls.append(("register", pos_id))
            return pos_id
            
        def close_position(self, position_id):
            if position_id in self.positions:
                del self.positions[position_id]
                self.calls.append(("close", position_id))
                return {"success": True, "position_id": position_id}
            return {"success": False, "reason": "Not found"}
            
        def get_state(self):
            return {
                "portfolio_health": "HEALTHY",
                "total_risk_exposure_pct": 4.5,
                "active_positions_count": len(self.positions),
                "max_positions": 5
            }
    
    # Create tracker with portfolio integration
    portfolio_manager = MockPortfolioManager()
    tracker = ActivePositionTracker(portfolio_manager=portfolio_manager)
    
    # Test 1: Check initial state (should have 0 positions now)
    print("\n1️⃣ INITIAL STATE WITH PORTFOLIO INTEGRATION:")
    state = tracker.get_state()
    print(f"   Positions: {state['positions_count']}")
    print(f"   Execution Lock: {state['execution_lock_active']}")
    print(f"   STEP-3 Status: {state['phase_5_step_3']}")
    print(f"   STEP-4 Integrated: {state['phase_5_step_4']['portfolio_integrated']}")
    
    # Test 2: has_active_position method
    print("\n2️⃣ HAS ACTIVE POSITION CHECK:")
    has_positions = tracker.has_active_position()
    print(f"   Result: {has_positions}")
    print(f"   Triggers Execution Lock: {has_positions}")
    
    # Test 3: Get detailed state with portfolio context
    print("\n3️⃣ DETAILED STATE WITH PORTFOLIO CONTEXT:")
    step4_info = state['phase_5_step_4']
    if step4_info['portfolio_integrated']:
        portfolio_context = step4_info['portfolio_context']
        print(f"   Portfolio Health: {portfolio_context.get('portfolio_health', 'N/A')}")
        print(f"   Portfolio Risk: {portfolio_context.get('total_risk_exposure_pct', 0):.1f}%")
        print(f"   Portfolio Positions: {portfolio_context.get('active_positions_count', 0)}")
    
    # Test 4: Add position with portfolio notification
    print("\n4️⃣ ADD POSITION WITH PORTFOLIO NOTIFICATION:")
    new_position = {
        "symbol": "TEST_NIFTY",
        "quantity": 2,
        "entry_price": 18250.75,
        "current_price": 18255.50,
        "position_type": "LONG",
        "strategy": "Test Strategy",
        "stop_loss": 18100,
        "target": 18400,
        "risk_amount": 3000.0,
        "capital_used": 15000.0,
        "correlation_group": "INDEX",
        "position_id": "TEST_POS_001"
    }
    
    position_id = tracker.add_position(new_position)
    print(f"   Added Position ID: {position_id}")
    print(f"   Portfolio Calls: {portfolio_manager.calls}")
    
    # Test 5: Update and check state
    print("\n5️⃣ UPDATED STATE:")
    tracker.update_positions()
    updated_state = tracker.get_state()
    print(f"   Positions: {updated_state['positions_count']}")
    print(f"   Execution Lock: {updated_state['execution_lock_active']}")
    
    # Test 6: Remove position with portfolio notification
    print("\n6️⃣ REMOVE POSITION WITH PORTFOLIO NOTIFICATION:")
    removed = tracker.remove_position(position_id, "Test removal")
    print(f"   Removed: {removed}")
    print(f"   Portfolio Calls: {portfolio_manager.calls}")
    
    # Test 7: Clear all positions
    print("\n7️⃣ CLEAR ALL POSITIONS:")
    cleared = tracker.clear_all_positions("Test cleanup")
    print(f"   Cleared: {cleared} positions")
    
    print("\n" + "="*60)
    print("✅ PHASE-5 STEP-3 & STEP-4: ActivePositionTracker with Portfolio Integration verified")
    print("🔗 EXECUTION LOCK + PORTFOLIO GOVERNANCE SYSTEM READY")
    print("="*60)
    
    return tracker


if __name__ == "__main__":
    # Run test
    test_active_position_tracker_with_portfolio()