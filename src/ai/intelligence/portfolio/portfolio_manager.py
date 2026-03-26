"""
PORTFOLIO MANAGER
📊 Intelligent Capital Allocator for Sharpe DeepSeek AI
Handles capital allocation, risk budgeting, drawdown tracking,
and portfolio-level performance analytics.
"""

from datetime import datetime


class PortfolioManager:
    def __init__(self, starting_equity: float = 100000.0):
        """
        Initialize PortfolioManager
        """
        self.starting_equity = starting_equity
        self.current_equity = starting_equity
        self.peak_equity = starting_equity
        self.total_pnl = 0.0
        self.equity_curve = []
        self.positions = []
        self.last_update = datetime.now()

        print(f"💹 [PortfolioManager] Initialized with ₹{self.starting_equity:,.2f}")

    # ================================================================
    # ✅ Core Portfolio Tracking
    # ================================================================
    def update_equity(self, new_equity: float):
        """Update the portfolio equity after trade updates or evaluation"""
        self.current_equity = new_equity
        self.peak_equity = max(self.peak_equity, self.current_equity)
        self.total_pnl = self.current_equity - self.starting_equity
        self.equity_curve.append(self.current_equity)

        if len(self.equity_curve) > 100:
            self.equity_curve.pop(0)

        self.last_update = datetime.now()

    @property
    def current_drawdown(self) -> float:
        """
        Calculate current drawdown percentage.
        Returns negative % if equity < peak.
        """
        if self.peak_equity <= 0:
            return 0.0
        dd = ((self.current_equity - self.peak_equity) / self.peak_equity) * 100
        return round(dd, 2)

    @property
    def max_drawdown(self) -> float:
        """
        Compute max historical drawdown from equity curve.
        """
        if len(self.equity_curve) < 2:
            return 0.0
        max_dd = 0
        peak = self.equity_curve[0]
        for equity in self.equity_curve:
            if equity > peak:
                peak = equity
            dd = (equity - peak) / peak * 100
            if dd < max_dd:
                max_dd = dd
        return round(max_dd, 2)

    # ================================================================
    # ✅ Position Management
    # ================================================================
    def add_position(self, symbol: str, qty: int, entry_price: float):
        """Add a new active position"""
        self.positions.append({
            "symbol": symbol,
            "qty": qty,
            "entry_price": entry_price,
            "timestamp": datetime.now()
        })
        print(f"📈 [PortfolioManager] Added {symbol} | Qty: {qty} | Price: ₹{entry_price}")

    def close_position(self, symbol: str, exit_price: float):
        """Close a position and calculate its PnL"""
        pos = next((p for p in self.positions if p["symbol"] == symbol), None)
        if not pos:
            print(f"⚠️ [PortfolioManager] No active position found for {symbol}")
            return 0.0

        pnl = (exit_price - pos["entry_price"]) * pos["qty"]
        self.positions.remove(pos)
        self.current_equity += pnl
        self.update_equity(self.current_equity)

        print(f"💰 [PortfolioManager] Closed {symbol} | Exit ₹{exit_price} | PnL ₹{pnl:.2f}")
        return pnl

    # ================================================================
    # ✅ Analytics & Insights
    # ================================================================
    def get_portfolio_summary(self) -> dict:
        """Return current portfolio state summary"""
        return {
            "current_equity": round(self.current_equity, 2),
            "total_pnl": round(self.total_pnl, 2),
            "current_drawdown": self.current_drawdown,
            "max_drawdown": self.max_drawdown,
            "open_positions": len(self.positions),
            "last_update": self.last_update.strftime("%Y-%m-%d %H:%M:%S")
        }

    def get_risk_state(self) -> str:
        """
        Return qualitative portfolio risk state
        based on drawdown and volatility.
        """
        dd = abs(self.current_drawdown)
        if dd < 3:
            return "SAFE"
        elif dd < 7:
            return "CAUTION"
        elif dd < 10:
            return "ALERT"
        else:
            return "DANGER"
