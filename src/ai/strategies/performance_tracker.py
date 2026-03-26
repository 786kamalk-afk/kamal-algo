class StrategyPerformanceTracker:
    """
    Tracks performance of each strategy
    """
    
    def __init__(self):
        self.performance = {}
        
    def record_trade(self, strategy_type: str, pnl: float):
        """Record trade result"""
        if strategy_type not in self.performance:
            self.performance[strategy_type] = {
                "trades": 0,
                "wins": 0,
                "losses": 0,
                "total_pnl": 0,
                "win_rate": 0,
                "avg_win": 0,
                "avg_loss": 0
            }
        
        stats = self.performance[strategy_type]
        stats["trades"] += 1
        stats["total_pnl"] += pnl
        
        if pnl > 0:
            stats["wins"] += 1
        else:
            stats["losses"] += 1
        
        # Update metrics
        stats["win_rate"] = stats["wins"] / stats["trades"] * 100
        
    def get_best_strategies(self, min_trades=10):
        """Get best performing strategies"""
        results = []
        
        for strategy_type, stats in self.performance.items():
            if stats["trades"] >= min_trades:
                results.append({
                    "strategy": strategy_type,
                    "win_rate": stats["win_rate"],
                    "total_pnl": stats["total_pnl"],
                    "trades": stats["trades"],
                    "avg_pnl_per_trade": stats["total_pnl"] / stats["trades"]
                })
        
        # Sort by win rate
        results.sort(key=lambda x: x["win_rate"], reverse=True)
        return results