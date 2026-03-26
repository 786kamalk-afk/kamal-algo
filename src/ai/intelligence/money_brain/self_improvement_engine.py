"""
SELF IMPROVEMENT ENGINE
🧠 MAIN LEARNING ENGINE FOR MONEY BRAIN
ROLE: Self-learning AI that improves from every trade
FIXED: Safe dict reads with .get() defaults
FIXED: All dict accesses use .get() with defaults
"""

from typing import Dict, Any, List
from datetime import datetime

# Import from money_memory
from src.ai.intelligence.money_memory.trade_memory_store import TradeMemoryStore, TradeMemory
from src.ai.intelligence.money_memory.trade_journal_engine import TradeJournalEngine
from src.ai.intelligence.money_memory.pattern_learning_brain import PatternLearningBrain
from src.ai.intelligence.money_memory.strategy_performance_tracker import StrategyPerformanceTracker
from src.ai.intelligence.money_memory.time_segment_memory import TimeSegmentMemory
from src.ai.intelligence.money_memory.confidence_calibration_engine import ConfidenceCalibrationEngine


class SelfImprovementEngine:
    """
    Main learning engine for Money Brain
    🔥 SAFE: All dict reads use .get() with defaults
    """
    
    def __init__(self, db_path="trade_memory.db"):
        print("\n" + "="*80)
        print("🧠 INITIALIZING SELF-IMPROVEMENT ENGINE (MONEY BRAIN)")
        print("="*80)
        
        # Initialize all modules from money_memory
        self.memory_store = TradeMemoryStore(db_path)
        self.journal = TradeJournalEngine()
        self.pattern_brain = PatternLearningBrain(self.memory_store)
        self.strategy_tracker = StrategyPerformanceTracker(self.memory_store)
        self.time_memory = TimeSegmentMemory(self.memory_store)
        self.confidence_engine = ConfidenceCalibrationEngine(self.memory_store)
        
        # Load existing data
        self._initialize_learning()
        
        print("✅ SELF-IMPROVEMENT ENGINE INITIALIZED")
        print("="*80)
    
    def _initialize_learning(self):
        """Initialize learning from existing data"""
        stats = self.memory_store.get_stats()
        total_trades = stats.get("total_trades", 0)
        
        if total_trades > 0:
            print(f"📊 LOADING EXISTING MEMORY: {total_trades} trades found")
            self.pattern_brain.analyze_patterns()
            self._generate_learning_report()
        else:
            print("📊 NO EXISTING MEMORY - READY TO LEARN")
    
    def update(self, trade_result: Dict[str, Any]) -> Dict[str, Any]:
        """Record trade and update learning"""
        return self.record_trade(trade_result)
    
    def record_trade(self, trade_data: Dict[str, Any]) -> Dict[str, Any]:
        """Record a completed trade"""
        try:
            # Create trade memory object
            trade = TradeMemory(
                trade_id=self._generate_trade_id(),
                timestamp=datetime.now().isoformat(),
                segment=trade_data.get("segment", "UNKNOWN"),
                market=trade_data.get("market", "UNKNOWN"),
                strategy=trade_data.get("strategy", "UNKNOWN"),
                direction=trade_data.get("direction", "NEUTRAL"),
                strike=trade_data.get("strike", "ATM"),
                entry_price=trade_data.get("entry_price", 0),
                exit_price=trade_data.get("exit_price", 0),
                stop_loss=trade_data.get("stop_loss", 0),
                target_1=trade_data.get("target_1", 0),
                target_2=trade_data.get("target_2", 0),
                pnl_amount=trade_data.get("pnl_amount", 0),
                pnl_percent=trade_data.get("pnl_percent", 0),
                result=trade_data.get("result", "UNKNOWN"),
                exit_reason=trade_data.get("exit_reason", ""),
                edge_score=trade_data.get("edge_score", 0.5),
                time_regime=trade_data.get("time_regime", ""),
                market_mood=trade_data.get("market_mood", "NEUTRAL"),
                volatility=trade_data.get("volatility", 0),
                context_snapshot=trade_data.get("context", {})
            )
            
            # Store in memory
            self.memory_store.store_trade(trade)
            
            # Update all learning modules
            self._update_all_modules(trade)
            
            # Generate journal entry
            journal_entry = self.journal.write_review(trade_data)
            
            print(f"\n📝 TRADE RECORDED: {trade.market} {trade.strategy} | PnL: {trade.pnl_percent:.2f}%")
            
            return {
                "status": "SUCCESS",
                "trade_id": trade.trade_id,
                "journal_entry": journal_entry,
                "learning_updated": True
            }
            
        except Exception as e:
            print(f"❌ ERROR recording trade: {e}")
            return {"status": "ERROR", "error": str(e)}
    
    def _generate_trade_id(self) -> str:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        random_suffix = str(hash(datetime.now()))[-4:]
        return f"TRD_{timestamp}_{random_suffix}"
    
    def _update_all_modules(self, trade: TradeMemory):
        """Update all learning modules with new trade"""
        self.strategy_tracker.update_strategy(trade)
        self.confidence_engine.update_with_trade({
            "result": trade.result,
            "pnl_percent": trade.pnl_percent,
            "edge_score": trade.edge_score
        })
        
        stats = self.memory_store.get_stats()
        if stats.get("total_trades", 0) % 5 == 0:
            self.pattern_brain.analyze_patterns()
    
    def get_pre_trade_advice(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Get AI advice before taking a trade"""
        strategy = context.get("strategy", "")
        market = context.get("market", "")
        proposed_edge = context.get("edge_score", 0.5)
        
        pattern_advice = self.pattern_brain.get_recommendation(context)
        time_advice = self.time_memory.get_segment_recommendation(strategy, market)
        confidence_advice = self.confidence_engine.get_trade_recommendation(proposed_edge, strategy)
        strategy_advice = self.strategy_tracker.get_strategy_recommendation()
        
        should_trade = all([
            pattern_advice.get("should_trade", True),
            time_advice.get("should_trade", True),
            confidence_advice.get("should_trade", True)
        ])
        
        # Calculate edge multiplier
        edge_multiplier = 1.0
        edge_multiplier *= time_advice.get("edge_multiplier", 1.0)
        edge_multiplier *= (1 + pattern_advice.get("confidence_boost", 0))
        
        # Get risk multiplier
        risk_multiplier = confidence_advice.get("risk_multiplier", 1.0)
        
        return {
            "should_trade": should_trade,
            "edge_multiplier": round(edge_multiplier, 2),
            "risk_multiplier": round(risk_multiplier, 2),
            "confidence_level": confidence_advice.get("confidence_level", 0.5),
            "preferred_strategies": strategy_advice.get("preferred_strategies", []),
            "avoid_strategies": strategy_advice.get("avoid_strategies", []),
            "warnings": [],
            "final_decision": "TRADE" if should_trade else "NO_TRADE"
        }
    
    def should_trade(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Check if should trade"""
        return self.get_pre_trade_advice(context)
    
    def evolve(self, rules):
        """Legacy method"""
        return {}
    
    def _generate_learning_report(self):
        """Generate learning report"""
        report = self.get_learning_report()
        
        # 🔥 FIXED: Safe reads with .get()
        win_rate = report.get("win_rate", 0)
        total_trades = report.get("total_trades", 0)
        
        print("\n📚 AI LEARNING REPORT")
        print(f"📊 Performance: {win_rate}% win rate ({total_trades} trades)")
    
    def get_learning_report(self) -> Dict[str, Any]:
        """Get learning report"""
        stats = self.memory_store.get_stats()
        
        # 🔥 FIXED: Safe reads with .get()
        best_strategies = []
        if self.strategy_tracker:
            best_strategies = self.strategy_tracker.get_best_strategies(3)
        
        return {
            "total_trades": stats.get("total_trades", 0),
            "win_rate": stats.get("win_rate", 0),
            "best_strategies": best_strategies,
            "memory_size": stats.get("memory_size", "0KB")
        }