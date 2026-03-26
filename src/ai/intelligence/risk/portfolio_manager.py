"""
PHASE-5 STEP-2: PORTFOLIO MANAGER
Manages multiple positions and calculates overall exposure
"""

from datetime import datetime, timedelta
from typing import Dict, List
import json

class PortfolioManager:
    """Manages portfolio of positions across all segments"""
    
    def __init__(self, initial_capital=100000):
        self.initial_capital = initial_capital
        self.current_capital = initial_capital
        self.positions = {}  # position_id -> position dict
        self.closed_positions = []
        self.portfolio_value = initial_capital
        self.max_drawdown = 0
        self.peak_value = initial_capital
        
        # Risk limits
        self.max_positions = 5
        self.max_portfolio_risk = 0.10  # 10% of portfolio at risk
        
        # Segment exposure limits
        self.segment_limits = {
            "INDEX_FNO": 0.25,  # Max 25% in indices
            "EQUITY_FNO": 0.20,  # Max 20% in equities
            "COMMODITY_FNO": 0.15,  # Max 15% in commodities
            "CURRENCY_FNO": 0.10   # Max 10% in currencies
        }
        
        # Performance tracking
        self.trade_history = []
        self.daily_pnl = []
        
        # Active positions tracking
        self.active_positions = []
        self.total_capital_used = 0
        self.total_risk_exposure = 0
    
    def add_position(self, trade_data, execution_result):
        """Add a new position to portfolio"""
        if len(self.positions) >= self.max_positions:
            return {"error": "Maximum positions limit reached"}
        
        # Validate quantity
        quantity = execution_result.get("quantity", 1)
        if quantity <= 0:
            return {"error": "Invalid quantity (must be > 0)"}
        
        # Create position ID
        position_id = f"POS_{int(datetime.now().timestamp())}"
        
        # Calculate position values
        position_value = trade_data.get("entry_price") * quantity * trade_data.get("lot_size", 1)
        risk_amount = abs(trade_data.get("entry_price") - trade_data.get("stop_loss")) * quantity * trade_data.get("lot_size", 1)
        
        # Create position object
        position = {
            "position_id": position_id,
            "symbol": trade_data.get("symbol"),
            "asset_type": trade_data.get("asset_type", "INDEX_FNO"),
            "segment": trade_data.get("segment", "INDEX"),
            "entry_price": trade_data.get("entry_price"),
            "current_price": trade_data.get("entry_price"),
            "quantity": quantity,
            "lot_size": trade_data.get("lot_size", 1),
            "stop_loss": trade_data.get("stop_loss"),
            "target": trade_data.get("target"),
            "transaction_type": trade_data.get("transaction_type", "BUY"),
            "entry_time": datetime.now().isoformat(),
            "status": "OPEN",
            "exit_price": None,
            "exit_time": None,
            "exit_reason": None,
            "pnl": 0,
            "pnl_percent": 0,
            "capital_used": position_value * 0.10,  # Margin used (10%)
            "risk_amount": risk_amount
        }
        
        # Add risk sizing data if available
        if "risk_sizing" in trade_data:
            position["risk_data"] = trade_data["risk_sizing"]
        
        # Check risk limits
        risk_check = self._check_position_risk(position)
        if not risk_check["allowed"]:
            return {"error": risk_check["reason"]}
        
        # Add to portfolio
        self.positions[position_id] = position
        self.active_positions.append(position_id)
        
        # Update totals
        self.total_capital_used += position["capital_used"]
        self.total_risk_exposure += risk_amount
        
        # Update capital (simulate margin blocked)
        trade_value = position["entry_price"] * position["quantity"] * position["lot_size"]
        self.current_capital -= trade_value * 0.10  # Assume 10% margin
        
        # Log trade
        self.trade_history.append({
            "timestamp": datetime.now().isoformat(),
            "action": "OPEN",
            "position_id": position_id,
            "trade_data": trade_data,
            "execution_result": execution_result
        })
        
        return {
            "success": True,
            "position_id": position_id,
            "message": f"Position added: {position['symbol']}"
        }
    
    def update_prices(self, price_updates):
        """Update prices for all positions"""
        for position_id, position in self.positions.items():
            symbol = position["symbol"]
            if symbol in price_updates:
                position["current_price"] = price_updates[symbol]
                
                # Calculate P&L
                if position["status"] == "OPEN":
                    price_diff = price_updates[symbol] - position["entry_price"]
                    if position["transaction_type"] == "SELL":
                        price_diff = -price_diff
                    
                    position["pnl"] = price_diff * position["quantity"] * position["lot_size"]
                    position["pnl_percent"] = (price_diff / position["entry_price"]) * 100
        
        # Update portfolio value
        self._update_portfolio_value()
        
        # Check exit conditions
        self._check_auto_exits()
    
    def close_position(self, position_id, exit_price, exit_reason="MANUAL"):
        """Close a position"""
        if position_id not in self.positions:
            return {"error": "Position not found"}
        
        position = self.positions[position_id]
        
        # Calculate final P&L
        price_diff = exit_price - position["entry_price"]
        if position["transaction_type"] == "SELL":
            price_diff = -price_diff
        
        position["exit_price"] = exit_price
        position["exit_time"] = datetime.now().isoformat()
        position["exit_reason"] = exit_reason
        position["status"] = "CLOSED"
        position["pnl"] = price_diff * position["quantity"] * position["lot_size"]
        position["pnl_percent"] = (price_diff / position["entry_price"]) * 100
        
        # Update totals
        if position_id in self.active_positions:
            self.active_positions.remove(position_id)
        self.total_capital_used -= position.get("capital_used", 0)
        self.total_risk_exposure -= position.get("risk_amount", 0)
        
        # Update capital (release margin + add/subtract P&L)
        trade_value = position["entry_price"] * position["quantity"] * position["lot_size"]
        self.current_capital += trade_value * 0.10  # Release margin
        self.current_capital += position["pnl"]     # Add P&L
        
        # Move to closed positions
        self.closed_positions.append(position)
        del self.positions[position_id]
        
        # Update portfolio
        self._update_portfolio_value()
        
        # Log closure
        self.trade_history.append({
            "timestamp": datetime.now().isoformat(),
            "action": "CLOSE",
            "position_id": position_id,
            "exit_price": exit_price,
            "exit_reason": exit_reason,
            "final_pnl": position["pnl"]
        })
        
        return {
            "success": True,
            "position_id": position_id,
            "final_pnl": position["pnl"],
            "pnl_percent": position["pnl_percent"]
        }
    
    def _check_position_risk(self, position):
        """Check if position exceeds risk limits"""
        position_value = position["entry_price"] * position["quantity"] * position["lot_size"]
        
        # Check single position limit (5% of portfolio)
        if position_value > self.portfolio_value * 0.05:
            return {
                "allowed": False,
                "reason": f"Position value {position_value} exceeds 5% limit"
            }
        
        # Check segment exposure
        segment = position.get("asset_type", "INDEX_FNO")
        segment_exposure = self._calculate_segment_exposure(segment)
        segment_limit = self.segment_limits.get(segment, 0.15)
        
        if segment_exposure + position_value > self.portfolio_value * segment_limit:
            return {
                "allowed": False,
                "reason": f"Segment {segment} exposure would exceed {segment_limit*100}% limit"
            }
        
        return {"allowed": True}
    
    def _calculate_segment_exposure(self, segment):
        """Calculate current exposure to a segment"""
        exposure = 0
        for position in self.positions.values():
            if position.get("asset_type") == segment and position["status"] == "OPEN":
                exposure += position["entry_price"] * position["quantity"] * position["lot_size"]
        return exposure
    
    def _update_portfolio_value(self):
        """Update total portfolio value"""
        open_positions_value = sum(
            pos["current_price"] * pos["quantity"] * pos["lot_size"]
            for pos in self.positions.values()
            if pos["status"] == "OPEN"
        )
        
        self.portfolio_value = self.current_capital + open_positions_value
        
        # Update drawdown
        if self.portfolio_value > self.peak_value:
            self.peak_value = self.portfolio_value
        
        current_drawdown = (self.peak_value - self.portfolio_value) / self.peak_value * 100
        if current_drawdown > self.max_drawdown:
            self.max_drawdown = current_drawdown
    
    def _check_auto_exits(self):
        """Check and execute automatic exits based on SL/Target"""
        positions_to_close = []
        
        for position_id, position in self.positions.items():
            if position["status"] != "OPEN":
                continue
            
            current_price = position["current_price"]
            
            # Check stop loss
            if position["transaction_type"] == "BUY":
                if current_price <= position["stop_loss"]:
                    positions_to_close.append({
                        "position_id": position_id,
                        "price": current_price,
                        "reason": "STOP_LOSS"
                    })
                elif current_price >= position["target"]:
                    positions_to_close.append({
                        "position_id": position_id,
                        "price": current_price,
                        "reason": "TARGET_HIT"
                    })
            else:  # SELL position
                if current_price >= position["stop_loss"]:
                    positions_to_close.append({
                        "position_id": position_id,
                        "price": current_price,
                        "reason": "STOP_LOSS"
                    })
                elif current_price <= position["target"]:
                    positions_to_close.append({
                        "position_id": position_id,
                        "price": current_price,
                        "reason": "TARGET_HIT"
                    })
        
        # Close positions
        for close_info in positions_to_close:
            self.close_position(
                close_info["position_id"],
                close_info["price"],
                close_info["reason"]
            )
    
    def get_portfolio_summary(self):
        """Get complete portfolio summary"""
        open_positions = len(self.positions)
        closed_positions = len(self.closed_positions)
        
        # Calculate totals
        total_realized_pnl = sum(pos["pnl"] for pos in self.closed_positions)
        unrealized_pnl = sum(pos["pnl"] for pos in self.positions.values())
        total_pnl = total_realized_pnl + unrealized_pnl
        
        # Calculate win rate
        winning_trades = len([pos for pos in self.closed_positions if pos["pnl"] > 0])
        win_rate = (winning_trades / len(self.closed_positions) * 100) if self.closed_positions else 0
        
        # Segment-wise summary
        segment_summary = {}
        for position in list(self.positions.values()) + self.closed_positions:
            segment = position.get("asset_type", "UNKNOWN")
            if segment not in segment_summary:
                segment_summary[segment] = {
                    "open_positions": 0,
                    "closed_positions": 0,
                    "total_pnl": 0,
                    "winning_trades": 0
                }
            
            if position["status"] == "OPEN":
                segment_summary[segment]["open_positions"] += 1
            else:
                segment_summary[segment]["closed_positions"] += 1
                segment_summary[segment]["total_pnl"] += position["pnl"]
                if position["pnl"] > 0:
                    segment_summary[segment]["winning_trades"] += 1
        
        return {
            "initial_capital": self.initial_capital,
            "current_capital": round(self.current_capital, 2),
            "portfolio_value": round(self.portfolio_value, 2),
            "open_positions": open_positions,
            "closed_positions": closed_positions,
            "total_realized_pnl": round(total_realized_pnl, 2),
            "unrealized_pnl": round(unrealized_pnl, 2),
            "total_pnl": round(total_pnl, 2),
            "total_return_percent": round((total_pnl / self.initial_capital) * 100, 2),
            "win_rate": round(win_rate, 2),
            "max_drawdown": round(self.max_drawdown, 2),
            "segment_summary": segment_summary,
            "timestamp": datetime.now().isoformat()
        }
    
    def get_state(self):
        """Get current portfolio state"""
        return {
            "active_positions_count": len(self.positions),
            "max_positions": self.max_positions,
            "portfolio_value": self.portfolio_value,
            "current_capital": self.current_capital,
            "max_drawdown": self.max_drawdown
        }
    
    def drawdown_exceeded(self):
        """Check if drawdown limit exceeded"""
        return self.max_drawdown > 20  # 20% max drawdown limit
    
    def can_open_new_position(self, proposed_risk=0, correlation_group="INDEX"):
        """
        PHASE-5 STEP-4: Check if portfolio can accept new position
        
        Returns:
            Dict with allowed status and reason
        """
        # Check maximum positions
        if len(self.positions) >= self.max_positions:
            return {
                "allowed": False,
                "reason": "MAX_POSITIONS_REACHED",
                "detail": f"Max positions {self.max_positions} reached"
            }
        
        # Check portfolio risk limit
        total_proposed_risk = self.total_risk_exposure + proposed_risk
        risk_percent = (total_proposed_risk / self.portfolio_value) * 100
        
        if risk_percent > (self.max_portfolio_risk * 100):
            return {
                "allowed": False,
                "reason": "PORTFOLIO_RISK_LIMIT_EXCEEDED",
                "detail": f"Portfolio risk {risk_percent:.1f}% > {self.max_portfolio_risk * 100}% limit"
            }
        
        # 🛑 CHECK 7: Asset class concentration limit (PHASE-5 STEP-5)
        asset_exposure = self.get_exposure_by_asset_class()
        current_asset_exposure = asset_exposure["exposure_by_asset"].get(correlation_group, 0)
        
        # Limit: Max 60% exposure to any single asset class
        if current_asset_exposure > 60:
            return {
                "allowed": False,
                "reason": "ASSET_CLASS_CONCENTRATION_LIMIT_EXCEEDED",
                "detail": f"{correlation_group} exposure {current_asset_exposure:.1f}% > 60% limit",
                "current_exposure_pct": current_asset_exposure,
                "limit": 60,
                "asset_class": correlation_group
            }
        
        return {
            "allowed": True,
            "reason": "ALL_CHECKS_PASSED",
            "portfolio_risk_percent": round(risk_percent, 2),
            "max_risk_allowed": self.max_portfolio_risk * 100,
            "positions_count": len(self.positions),
            "max_positions": self.max_positions
        }
    
    def get_exposure_by_asset_class(self) -> Dict[str, float]:
        """
        PHASE-5 STEP-5: Get exposure by asset class
        
        Returns:
            Dict with exposure percentage by asset class
        """
        # Note: In a real implementation, you would import CorrelationEngine
        # For now, we'll use a simplified version
        asset_exposure = {}
        asset_risk = {}
        
        for pos_id in self.active_positions:
            if pos_id in self.positions:
                position = self.positions[pos_id]
                
                # Determine asset class from position data
                # In real implementation: asset_class = correlation_engine.get_asset_class(symbol)
                asset_class = position.get("segment", "INDEX")  # Simplified
                
                # Accumulate exposure
                asset_exposure[asset_class] = asset_exposure.get(asset_class, 0) + position.get("capital_used", 0)
                asset_risk[asset_class] = asset_risk.get(asset_class, 0) + position.get("risk_amount", 0)
        
        # Convert to percentages
        total_capital_used = max(self.total_capital_used, 0.01)  # Avoid division by zero
        total_risk = max(self.total_risk_exposure, 0.01)  # Avoid division by zero
        
        exposure_pct = {}
        risk_pct = {}
        
        for asset_class, exposure in asset_exposure.items():
            exposure_pct[asset_class] = (exposure / total_capital_used) * 100
            risk_pct[asset_class] = (asset_risk.get(asset_class, 0) / total_risk) * 100
        
        return {
            "exposure_by_asset": exposure_pct,
            "risk_by_asset": risk_pct,
            "asset_class_concentration": self._get_asset_concentration_warning(exposure_pct),
            "phase_5_step_5": "ASSET_CLASS_ANALYSIS"
        }
    
    def _get_asset_concentration_warning(self, exposure_pct: Dict[str, float]) -> List[str]:
        """Get warnings for asset class concentration"""
        warnings = []
        
        for asset_class, pct in exposure_pct.items():
            if pct > 60:
                warnings.append(f"High {asset_class} concentration: {pct:.1f}%")
            elif pct > 40:
                warnings.append(f"Moderate {asset_class} concentration: {pct:.1f}%")
        
        return warnings
    
    def save_portfolio_state(self, filename="portfolio_state.json"):
        """Save portfolio state to file"""
        state = {
            "portfolio_summary": self.get_portfolio_summary(),
            "open_positions": list(self.positions.values()),
            "recent_closed_positions": self.closed_positions[-20:] if self.closed_positions else [],
            "timestamp": datetime.now().isoformat()
        }
        
        with open(filename, 'w') as f:
            json.dump(state, f, indent=2, default=str)
        
        return filename