class CommodityPerformanceTracker:
    """
    Track commodity strategy performance
    """
    
    def __init__(self):
        self.performance_data = {}
        self.seasonal_analysis = {}
        
    def analyze_commodity_performance(self, commodity: str, 
                                    trades_data: List[Dict]) -> Dict:
        """Analyze performance for a commodity"""
        
        if not trades_data:
            return {}
        
        # Calculate basic metrics
        total_trades = len(trades_data)
        winning_trades = [t for t in trades_data if t.get("pnl", 0) > 0]
        losing_trades = [t for t in trades_data if t.get("pnl", 0) <= 0]
        
        win_rate = len(winning_trades) / total_trades * 100 if total_trades > 0 else 0
        total_pnl = sum(t.get("pnl", 0) for t in trades_data)
        avg_win = np.mean([t.get("pnl", 0) for t in winning_trades]) if winning_trades else 0
        avg_loss = np.mean([t.get("pnl", 0) for t in losing_trades]) if losing_trades else 0
        
        # Strategy performance
        strategies = {}
        for trade in trades_data:
            strategy = trade.get("strategy", "UNKNOWN")
            if strategy not in strategies:
                strategies[strategy] = {"trades": 0, "pnl": 0, "wins": 0}
            
            strategies[strategy]["trades"] += 1
            strategies[strategy]["pnl"] += trade.get("pnl", 0)
            if trade.get("pnl", 0) > 0:
                strategies[strategy]["wins"] += 1
        
        # Seasonal analysis
        monthly_performance = self._analyze_monthly_performance(trades_data)
        
        return {
            "commodity": commodity,
            "total_trades": total_trades,
            "win_rate": round(win_rate, 1),
            "total_pnl": round(total_pnl, 2),
            "avg_pnl_per_trade": round(total_pnl / total_trades, 2) if total_trades > 0 else 0,
            "profit_factor": abs(avg_win / avg_loss) if avg_loss != 0 else float('inf'),
            "strategies": strategies,
            "monthly_performance": monthly_performance,
            "best_strategy": max(strategies.items(), 
                               key=lambda x: x[1]["pnl"] / max(x[1]["trades"], 1))[0] if strategies else None
        }
    
    def _analyze_monthly_performance(self, trades_data: List[Dict]) -> Dict:
        """Analyze performance by month"""
        monthly = {}
        
        for trade in trades_data:
            month = trade.get("entry_time", datetime.now()).month
            if month not in monthly:
                monthly[month] = {"trades": 0, "pnl": 0, "wins": 0}
            
            monthly[month]["trades"] += 1
            monthly[month]["pnl"] += trade.get("pnl", 0)
            if trade.get("pnl", 0) > 0:
                monthly[month]["wins"] += 1
        
        # Calculate win rate by month
        for month, data in monthly.items():
            if data["trades"] > 0:
                data["win_rate"] = data["wins"] / data["trades"] * 100
                data["avg_pnl"] = data["pnl"] / data["trades"]
            else:
                data["win_rate"] = 0
                data["avg_pnl"] = 0
        
        return monthly