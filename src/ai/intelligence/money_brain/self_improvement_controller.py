"""
SELF IMPROVEMENT CONTROLLER
🧠 FINAL LEARNING BOSS
ROLE: Combine all learning, give feedback to MasterMoneyOrchestrator
MONEY MEMORY INTEGRATION: Complete pre-trade advice with risk_multiplier
FIXED: Error handling in get_pre_trade_advice
FIXED: Safe dict reads with .get() defaults
FIXED: All PnL and win_rate accesses use .get() with defaults
🔥 FIX #2: Strategy Win-Rate Optimizer - AI learns best strategy
"""

from typing import Dict, Any, List
import json
from datetime import datetime

from .trade_memory_store import TradeMemoryStore, TradeMemory
from .trade_journal_engine import TradeJournalEngine
from .pattern_learning_brain import PatternLearningBrain
from .strategy_performance_tracker import StrategyPerformanceTracker
from .time_segment_memory import TimeSegmentMemory
from .confidence_calibration_engine import ConfidenceCalibrationEngine


class SelfImprovementController:
    """Main brain that connects all learning modules"""
    
    def __init__(self, db_path="trade_memory.db"):
        print("\n" + "="*80)
        print("🧠 INITIALIZING SELF-IMPROVEMENT AI")
        print("="*80")
        
        # Initialize all modules
        self.memory_store = TradeMemoryStore(db_path)
        self.journal = TradeJournalEngine()
        self.pattern_brain = PatternLearningBrain(self.memory_store)
        self.strategy_tracker = StrategyPerformanceTracker(self.memory_store)
        self.time_memory = TimeSegmentMemory(self.memory_store)
        self.confidence_engine = ConfidenceCalibrationEngine(self.memory_store)
        
        # 🔥 FIX #2: Strategy Stats for Win-Rate Tracking
        self.strategy_stats = {}
        
        # Load existing data
        self._initialize_learning()
        
        print("✅ SELF-IMPROVEMENT AI INITIALIZED")
        print("="*80")
    
    def _initialize_learning(self):
        """Initialize learning from existing data"""
        # Get memory stats
        stats = self.memory_store.get_stats()
        total_trades = stats.get("total_trades", 0)
        
        if total_trades > 0:
            print(f"📊 LOADING EXISTING MEMORY: {total_trades} trades found")
            
            # Analyze patterns
            self.pattern_brain.analyze_patterns()
            
            # Generate learning report
            self._generate_learning_report()
        else:
            print("📊 NO EXISTING MEMORY - READY TO LEARN")
    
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
            
            # 🔥 FIX #2: STRATEGY WIN-RATE TRACKING
            strategy = trade_data.get("strategy", "UNKNOWN")
            pnl = trade_data.get("pnl", 0)
            pnl_amount = trade_data.get("pnl_amount", pnl)
            
            # Initialize strategy stats if not exists
            if strategy not in self.strategy_stats:
                self.strategy_stats[strategy] = {
                    "wins": 0,
                    "losses": 0,
                    "total_pnl": 0.0,
                    "avg_edge": 0.0,
                    "total_edge": 0.0,
                    "trade_count": 0
                }
            
            # Update win/loss based on PnL
            if pnl_amount > 0:
                self.strategy_stats[strategy]["wins"] += 1
            elif pnl_amount < 0:
                self.strategy_stats[strategy]["losses"] += 1
            
            # Update total PnL
            self.strategy_stats[strategy]["total_pnl"] += pnl_amount
            
            # Update edge tracking
            edge = trade_data.get("edge_score", 0.5)
            self.strategy_stats[strategy]["total_edge"] += edge
            self.strategy_stats[strategy]["trade_count"] += 1
            self.strategy_stats[strategy]["avg_edge"] = (
                self.strategy_stats[strategy]["total_edge"] / 
                self.strategy_stats[strategy]["trade_count"]
            )
            
            # Store in memory
            self.memory_store.store_trade(trade)
            
            # Update all learning modules
            self._update_all_modules(trade)
            
            # Generate journal entry
            journal_entry = self.journal.write_review(trade_data)
            
            # Print summary with strategy stats
            total = self.strategy_stats[strategy]["wins"] + self.strategy_stats[strategy]["losses"]
            win_rate = (self.strategy_stats[strategy]["wins"] / total * 100) if total > 0 else 0
            
            print(f"\n📝 TRADE RECORDED: {trade.market} {trade.strategy} | PnL: {trade.pnl_percent:.2f}%")
            print(f"📊 Strategy {strategy} Win Rate: {win_rate:.1f}% ({total} trades)")
            print(f"📓 JOURNAL ENTRY SAVED")
            
            # 🔥 Show best strategy after every 5 trades
            stats = self.memory_store.get_stats()
            if stats.get("total_trades", 0) % 5 == 0:
                best_strategy = self.get_best_strategy()
                if best_strategy:
                    best_data = self.strategy_stats.get(best_strategy, {})
                    best_total = best_data.get("wins", 0) + best_data.get("losses", 0)
                    best_win_rate = (best_data.get("wins", 0) / best_total * 100) if best_total > 0 else 0
                    print(f"\n🏆 CURRENT BEST STRATEGY: {best_strategy}")
                    print(f"   Win Rate: {best_win_rate:.1f}% | Trades: {best_total}")
            
            return {
                "status": "SUCCESS",
                "trade_id": trade.trade_id,
                "journal_entry": journal_entry,
                "learning_updated": True
            }
            
        except Exception as e:
            print(f"❌ ERROR recording trade: {e}")
            return {"status": "ERROR", "error": str(e)}
    
    # 🔥 FIX #2: GET BEST STRATEGY METHOD
    def get_best_strategy(self, min_trades: int = 5) -> str:
        """
        Get the best performing strategy based on win rate
        Args:
            min_trades: Minimum trades required for consideration
        Returns:
            Best strategy name or None
        """
        best_strategy = None
        best_win_rate = 0
        best_data = {}
        
        for strategy, data in self.strategy_stats.items():
            total = data.get("wins", 0) + data.get("losses", 0)
            
            # Skip strategies with insufficient data
            if total < min_trades:
                continue
            
            win_rate = data.get("wins", 0) / total if total > 0 else 0
            
            # Consider both win rate and total PnL
            if win_rate > best_win_rate:
                best_win_rate = win_rate
                best_strategy = strategy
                best_data = data
            elif win_rate == best_win_rate and best_strategy:
                # If win rates are equal, pick the one with better PnL
                current_pnl = data.get("total_pnl", 0)
                best_pnl = best_data.get("total_pnl", 0)
                if current_pnl > best_pnl:
                    best_strategy = strategy
                    best_data = data
        
        if best_strategy:
            total = best_data.get("wins", 0) + best_data.get("losses", 0)
            win_rate = (best_data.get("wins", 0) / total * 100) if total > 0 else 0
            print(f"\n🏆 BEST STRATEGY IDENTIFIED: {best_strategy}")
            print(f"   Win Rate: {win_rate:.1f}%")
            print(f"   Total PnL: ₹{best_data.get('total_pnl', 0):,.2f}")
            print(f"   Trades: {total}")
        
        return best_strategy
    
    # 🔥 FIX #2: GET STRATEGY PERFORMANCE SUMMARY
    def get_strategy_performance(self, strategy: str = None) -> Dict[str, Any]:
        """Get performance summary for all or specific strategy"""
        if strategy:
            data = self.strategy_stats.get(strategy, {})
            total = data.get("wins", 0) + data.get("losses", 0)
            win_rate = (data.get("wins", 0) / total * 100) if total > 0 else 0
            
            return {
                "strategy": strategy,
                "wins": data.get("wins", 0),
                "losses": data.get("losses", 0),
                "total_trades": total,
                "win_rate": round(win_rate, 1),
                "total_pnl": round(data.get("total_pnl", 0), 2),
                "avg_edge": round(data.get("avg_edge", 0), 3)
            }
        
        # Return all strategies
        result = {}
        for strat, data in self.strategy_stats.items():
            total = data.get("wins", 0) + data.get("losses", 0)
            win_rate = (data.get("wins", 0) / total * 100) if total > 0 else 0
            
            result[strat] = {
                "wins": data.get("wins", 0),
                "losses": data.get("losses", 0),
                "total_trades": total,
                "win_rate": round(win_rate, 1),
                "total_pnl": round(data.get("total_pnl", 0), 2)
            }
        
        return result
    
    # 🔥 FIX #2: GET STRATEGY RANKING
    def get_strategy_ranking(self, min_trades: int = 5) -> List[Dict[str, Any]]:
        """Get all strategies ranked by performance"""
        rankings = []
        
        for strategy, data in self.strategy_stats.items():
            total = data.get("wins", 0) + data.get("losses", 0)
            
            if total < min_trades:
                continue
            
            win_rate = data.get("wins", 0) / total if total > 0 else 0
            profit_factor = abs(data.get("total_pnl", 0)) / 100  # Simplified
            
            rankings.append({
                "strategy": strategy,
                "win_rate": round(win_rate * 100, 1),
                "total_trades": total,
                "wins": data.get("wins", 0),
                "losses": data.get("losses", 0),
                "total_pnl": round(data.get("total_pnl", 0), 2),
                "avg_edge": round(data.get("avg_edge", 0), 3),
                "score": round(win_rate * 100 + profit_factor, 1)  # Combined score
            })
        
        # Sort by score descending
        rankings.sort(key=lambda x: x["score"], reverse=True)
        return rankings
    
    def _generate_trade_id(self) -> str:
        """Generate unique trade ID"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        random_suffix = str(hash(datetime.now()))[-4:]
        return f"TRD_{timestamp}_{random_suffix}"
    
    def _update_all_modules(self, trade: TradeMemory):
        """Update all learning modules with new trade"""
        # Update strategy tracker
        self.strategy_tracker.update_strategy(trade)
        
        # Update confidence calibration
        self.confidence_engine.update_with_trade({
            "result": trade.result,
            "pnl_percent": trade.pnl_percent,
            "edge_score": trade.edge_score
        })
        
        # Re-analyze patterns (periodically)
        stats = self.memory_store.get_stats()
        total_trades = stats.get("total_trades", 0)
        
        if total_trades % 5 == 0:  # Every 5 trades
            self.pattern_brain.analyze_patterns()
    
    # ======================================================================
    # 🔥 MONEY MEMORY PUBLIC METHOD 1: Pre-trade advice
    # ======================================================================
    def get_pre_trade_advice(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get AI advice before taking a trade
        Called from scan_engine.py for Injection #1 and #2
        Returns: should_trade, edge_multiplier, risk_multiplier, etc.
        """
        try:
            strategy = context.get("strategy", "")
            market = context.get("market", "")
            segment = context.get("segment", "")
            proposed_edge = context.get("edge_score", 0.5)
            time_regime = context.get("time_regime", "")
            
            # 🔥 FIX #2: Check strategy performance before trade
            if strategy in self.strategy_stats:
                stats = self.strategy_stats[strategy]
                total = stats.get("wins", 0) + stats.get("losses", 0)
                if total >= 5:
                    win_rate = stats.get("wins", 0) / total
                    if win_rate < 0.4:  # Less than 40% win rate
                        context["strategy_warning"] = f"Strategy {strategy} has low win rate: {win_rate:.1%}"
            
            # Collect advice from all modules with error handling
            try:
                pattern_advice = self.pattern_brain.get_recommendation(context)
            except:
                pattern_advice = {"should_trade": True, "confidence_boost": 0}
            
            try:
                time_advice = self.time_memory.get_segment_recommendation(strategy, market)
            except:
                time_advice = {"should_trade": True, "edge_multiplier": 1.0}
            
            try:
                confidence_advice = self.confidence_engine.get_trade_recommendation(proposed_edge, strategy)
            except:
                confidence_advice = {"should_trade": True, "risk_multiplier": 1.0, "confidence_level": 0.5}
            
            try:
                strategy_advice = self.strategy_tracker.get_strategy_recommendation()
            except:
                strategy_advice = {"preferred_strategies": [], "avoid_strategies": []}
            
            # Combine all advice
            should_trade = all([
                pattern_advice.get("should_trade", True),
                time_advice.get("should_trade", True),
                confidence_advice.get("should_trade", True)
            ])
            
            # Calculate overall confidence
            confidence_factors = [
                pattern_advice.get("confidence_boost", 0),
                time_advice.get("confidence_adjustment", 0),
                (confidence_advice.get("confidence_level", 0.5) - 0.5) * 0.5
            ]
            
            base_confidence = 0.5
            overall_confidence = base_confidence + sum(confidence_factors)
            overall_confidence = max(0.3, min(0.9, overall_confidence))
            
            # Calculate edge multiplier (time boost + pattern boost)
            edge_multiplier = 1.0
            edge_multiplier *= time_advice.get("edge_multiplier", 1.0)
            edge_multiplier *= (1 + pattern_advice.get("confidence_boost", 0))
            
            # Get risk multiplier from confidence engine (for Injection #2)
            risk_multiplier = confidence_advice.get("risk_multiplier", 1.0)
            
            # Get strategy preferences (for Injection #3)
            preferred_strategies = strategy_advice.get("preferred_strategies", [])
            avoid_strategies = strategy_advice.get("avoid_strategies", [])
            
            # 🔥 FIX #2: Add strategy performance to preferences
            best_strategy = self.get_best_strategy(min_trades=5)
            if best_strategy and best_strategy not in preferred_strategies:
                preferred_strategies.append(best_strategy)
            
            # Generate warnings
            warnings = []
            if not pattern_advice.get("should_trade", True):
                warnings.append(f"Pattern: {pattern_advice.get('warning', 'Unknown pattern issue')}")
            if not time_advice.get("should_trade", True):
                warnings.append(f"Time: {time_advice.get('reason', 'Bad timing')}")
            if not confidence_advice.get("should_trade", True):
                warnings.append(f"Confidence: Edge too low")
            
            # Get strategy performance
            try:
                strategy_stats = self.strategy_tracker.strategy_stats.get(strategy, {})
            except:
                strategy_stats = {}
            
            advice = {
                # Core decisions
                "should_trade": should_trade,
                "final_decision": "TRADE" if should_trade else "NO_TRADE",
                
                # For Injection #1 - Edge adjustment
                "edge_multiplier": round(edge_multiplier, 2),
                "overall_confidence": round(overall_confidence, 2),
                
                # For Injection #2 - Risk multiplier
                "risk_multiplier": round(risk_multiplier, 2),
                "confidence_level": confidence_advice.get("confidence_level", 0.5),
                
                # For Injection #3 - Strategy filter
                "preferred_strategies": preferred_strategies,
                "avoid_strategies": avoid_strategies,
                
                # Additional info
                "proposed_edge": proposed_edge,
                "minimum_required_edge": confidence_advice.get("required_edge", 0.55),
                "warnings": warnings,
                "recommendations": [],
                "module_analysis": {
                    "pattern_brain": pattern_advice,
                    "time_memory": time_advice,
                    "confidence_engine": confidence_advice
                },
                "strategy_performance": {
                    "win_rate": strategy_stats.get("win_rate", "N/A"),
                    "total_trades": strategy_stats.get("total_trades", 0),
                    "profit_factor": strategy_stats.get("profit_factor", "N/A")
                },
                "time_segment": self.time_memory.get_current_segment(market=market) if hasattr(self.time_memory, 'get_current_segment') else {}
            }
            
            # Add specific recommendations
            if should_trade:
                if overall_confidence > 0.7:
                    advice["recommendations"].append("High confidence - proceed with plan")
                else:
                    advice["recommendations"].append("Moderate confidence - consider smaller size")
            else:
                advice["recommendations"].append("Multiple warnings - better to wait")
            
            return advice
            
        except Exception as e:
            print(f"⚠️ Error in get_pre_trade_advice: {e}")
            # Safe fallback
            return {
                "should_trade": True,
                "final_decision": "TRADE",
                "edge_multiplier": 1.0,
                "overall_confidence": 0.5,
                "risk_multiplier": 1.0,
                "confidence_level": 0.5,
                "preferred_strategies": [],
                "avoid_strategies": [],
                "proposed_edge": context.get("edge_score", 0.5),
                "minimum_required_edge": 0.55,
                "warnings": [],
                "recommendations": ["Using fallback advice due to error"],
                "module_analysis": {},
                "strategy_performance": {},
                "time_segment": {}
            }
    
    # ======================================================================
    # 🔥 MONEY MEMORY PUBLIC METHOD 2: Get learning report
    # ======================================================================
    def get_learning_report(self) -> Dict[str, Any]:
        """Get comprehensive learning report"""
        try:
            # Get data from all modules
            memory_stats = self.memory_store.get_stats()
            pattern_summary = self.pattern_brain.get_pattern_summary()
            time_insights = self.time_memory.get_time_insights()
            calibration_report = self.confidence_engine.get_calibration_report()
            best_strategies = self.strategy_tracker.get_best_strategies(3)
            worst_strategies = self.strategy_tracker.get_worst_strategies(2)
            
            # 🔥 FIX #2: Add strategy ranking
            strategy_ranking = self.get_strategy_ranking(min_trades=5)
            best_strategy = self.get_best_strategy(min_trades=5)
            
            # Generate overall assessment
            total_trades = memory_stats.get("total_trades", 0)
            win_rate = memory_stats.get("win_rate", 0)
            
            if total_trades < 10:
                learning_stage = "EARLY_LEARNING"
                assessment = "Need more data for meaningful learning"
            elif win_rate > 55:
                learning_stage = "PROFICIENT"
                assessment = "Performing well, continue current approach"
            else:
                learning_stage = "NEEDS_IMPROVEMENT"
                assessment = "Review strategies, focus on high-probability setups"
            
            report = {
                "learning_summary": {
                    "total_trades": total_trades,
                    "win_rate": win_rate,
                    "learning_stage": learning_stage,
                    "assessment": assessment,
                    "memory_size": memory_stats.get("memory_size", "0KB"),
                    "best_strategy": best_strategy
                },
                "performance_analysis": {
                    "best_strategies": best_strategies,
                    "worst_strategies": worst_strategies,
                    "strategy_ranking": strategy_ranking[:5],  # Top 5
                    "pattern_insights": pattern_summary,
                    "time_based_insights": time_insights
                },
                "risk_management": {
                    "confidence_calibration": calibration_report,
                    "current_risk_multiplier": self.confidence_engine.risk_multiplier if hasattr(self.confidence_engine, 'risk_multiplier') else 1.0,
                    "recommended_position_sizes": self.confidence_engine._get_position_adjustment() if hasattr(self.confidence_engine, '_get_position_adjustment') else {}
                },
                "key_learnings": self._extract_key_learnings(),
                "next_improvements": self._suggest_improvements()
            }
            
            return report
        except Exception as e:
            print(f"⚠️ Error generating learning report: {e}")
            return {"error": str(e), "learning_summary": {"total_trades": 0}}
    
    def _extract_key_learnings(self) -> List[str]:
        """Extract key learning points from all modules"""
        learnings = []
        
        try:
            # From pattern brain
            patterns = self.pattern_brain.get_pattern_summary()
            if patterns.get("top_patterns"):
                for pattern in patterns["top_patterns"][:2]:
                    learnings.append(f"Pattern: {pattern.get('strategy')} works in {pattern.get('time_regime', '')}")
            
            # From time memory
            time_insights = self.time_memory.get_time_insights()
            for edge in time_insights.get("high_edge_segments", [])[:2]:
                learnings.append(f"Time edge: {edge.get('segment')} ({edge.get('win_rate')}% win rate)")
            
            # From strategy tracker
            best = self.strategy_tracker.get_best_strategies(2)
            for strat in best:
                learnings.append(f"Best strategy: {strat['strategy']} ({strat['win_rate']}% win rate)")
            
            # 🔥 FIX #2: Add best strategy from our tracking
            best_strategy = self.get_best_strategy(min_trades=5)
            if best_strategy:
                data = self.strategy_stats.get(best_strategy, {})
                total = data.get("wins", 0) + data.get("losses", 0)
                win_rate = (data.get("wins", 0) / total * 100) if total > 0 else 0
                learnings.append(f"🏆 Best overall: {best_strategy} ({win_rate:.1f}% win rate)")
                
        except:
            pass
        
        return learnings
    
    def _suggest_improvements(self) -> List[str]:
        """Suggest areas for improvement"""
        suggestions = []
        
        try:
            stats = self.memory_store.get_stats()
            total_trades = stats.get("total_trades", 0)
            
            if total_trades < 20:
                suggestions.append("Need more trade data (aim for 20+ trades)")
            
            # 🔥 FIX #2: Suggest avoiding worst strategies
            worst_strategies = []
            for strategy, data in self.strategy_stats.items():
                total = data.get("wins", 0) + data.get("losses", 0)
                if total >= 5:
                    win_rate = data.get("wins", 0) / total
                    if win_rate < 0.4:  # Less than 40% win rate
                        worst_strategies.append({
                            "strategy": strategy,
                            "win_rate": round(win_rate * 100, 1)
                        })
            
            for strat in worst_strategies[:2]:
                suggestions.append(f"Consider avoiding {strat['strategy']} (win rate: {strat['win_rate']}%)")
            
            # Suggest best strategy
            best_strategy = self.get_best_strategy(min_trades=5)
            if best_strategy:
                suggestions.append(f"Focus more on {best_strategy} - your best performer")
            
            calibration = self.confidence_engine.get_calibration_report()
            if calibration.get("calibration_state", {}).get("status") == "SAFETY_MODE":
                suggestions.append("Currently in safety mode - focus on risk management")
        except:
            pass
        
        return suggestions
    
    def _generate_learning_report(self):
        """Generate and print learning report"""
        report = self.get_learning_report()
        
        print("\n" + "="*80)
        print("📚 AI LEARNING REPORT")
        print("="*80)
        
        summary = report.get("learning_summary", {})
        win_rate = summary.get("win_rate", 0)
        total_trades = summary.get("total_trades", 0)
        learning_stage = summary.get("learning_stage", "UNKNOWN")
        assessment = summary.get("assessment", "No assessment available")
        best_strategy = summary.get("best_strategy", "Unknown")
        
        print(f"📊 Performance: {win_rate}% win rate ({total_trades} trades)")
        print(f"🧠 Learning Stage: {learning_stage}")
        print(f"📝 Assessment: {assessment}")
        print(f"🏆 Best Strategy: {best_strategy}")
        
        # Print key learnings
        key_learnings = report.get("key_learnings", [])
        if key_learnings:
            print("\n🔑 KEY LEARNINGS:")
            for learning in key_learnings[:3]:
                print(f"   • {learning}")
        
        # Print suggestions
        next_improvements = report.get("next_improvements", [])
        if next_improvements:
            print("\n🎯 SUGGESTED IMPROVEMENTS:")
            for suggestion in next_improvements[:3]:
                print(f"   • {suggestion}")
        
        print("="*80)
    
    def update(self, trade_result: Dict[str, Any]) -> Dict[str, Any]:
        """Main update method (for integration with orchestrator)"""
        return self.record_trade(trade_result)
    
    def should_trade(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Main decision method (for integration)"""
        return self.get_pre_trade_advice(context)