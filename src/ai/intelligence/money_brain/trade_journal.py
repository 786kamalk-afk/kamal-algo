"""
TRADE JOURNAL ENGINE
📓 HUMAN-STYLE TRADE JOURNAL (AI WRITES)
ROLE: AI writes review in trader language
🔥 UPDATED: Now includes central decision analysis
"""
from typing import Dict, Any, List
from datetime import datetime
import random


class TradeJournalEngine:
    """AI writes trade reviews like experienced trader"""
    
    def __init__(self):
        self.templates = {
            "WIN": [
                "Setup perfect tha. Entry timing achi thi. SL discipline maintain ki.",
                "Strategy plan ke hisab se execute hua. Market ne support diya.",
                "Edge sahi calculate kiya. Risk reward justify kiya.",
                "Central decision sahi tha. Layers aligned perfectly."
            ],
            "LOSS": [
                "Market unexpected move kar gaya. Setup break ho gaya.",
                "Entry thoda early ho gaya. Patience ki kami thi.",
                "Volatility zyada thi, SL hit ho gaya.",
                "Central decision theek tha but market conditions changed."
            ],
            "SCRATCH": [
                "Market range-bound raha. Opportunity nahi bana.",
                "Breakout fake nikla. Safe exit le liya.",
                "Theta ne premium kha liya. Bina loss exit."
            ]
        }
        
        self.lessons = [
            "Next time: Entry aur patience",
            "Improve: SL placement",
            "Watch: News events timing",
            "Remember: Overtrade nahi karna",
            "Focus: High probability setups only",
            "Trust: Central decision but add confirmation",
            "Learn: Gamma regime impact on trades"
        ]
    
    def write_review(self, trade_data: Dict[str, Any]) -> str:
        """Write human-style trade review with central decision"""
        
        result = trade_data.get("result", "UNKNOWN")
        strategy = trade_data.get("strategy", "Unknown")
        market = trade_data.get("market", "Unknown")
        pnl = trade_data.get("pnl_percent", 0)
        
        # 🔥 NEW: Extract central decision data
        central_decision = trade_data.get("central_decision", {})
        central_decision_text = ""
        
        if central_decision:
            central_decision_text = f"""
🤖 CENTRAL DECISION ANALYSIS:
   Decision: {central_decision.get('decision', 'UNKNOWN')}
   Confidence: {central_decision.get('confidence', 0):.2%}
   Direction: {central_decision.get('direction', 'NEUTRAL')}
   Reason: {central_decision.get('reason', 'N/A')[:150]}
   
   📊 Layer Scores:
"""
            if central_decision.get("scores"):
                for layer, score in central_decision.get("scores", {}).items():
                    central_decision_text += f"   • {layer}: {score:.2f}\n"
        
        # Select template
        template = random.choice(self.templates.get(result, ["Trade completed."]))
        lesson = random.choice(self.lessons)
        
        # Create timestamp
        timestamp = datetime.now().strftime("%d %b %Y, %I:%M %p")
        
        # Write review
        review = f"""
📓 TRADE REVIEW ({timestamp})
━━━━━━━━━━━━━━━━━━━━━━━━━━
MARKET: {market}
STRATEGY: {strategy}
RESULT: {result}
PnL: {pnl:.2f}%

📝 OBSERVATION:
• {template}
{central_decision_text}
🎯 LESSON:
• {lesson}

✅ TAKEAWAY:
• Discipline maintain rahi
• Risk limit respected
• Journal updated
• Central decision recorded for learning

━━━━━━━━━━━━━━━━━━━━━━━━━━
AI LEARNING ACTIVE ✅
"""
        return review
    
    # 🔥 NEW: Write review from trade data with central decision
    def write_review_from_trade(self, trade: Dict[str, Any]) -> str:
        """Write review directly from trade dict"""
        return self.write_review({
            "result": trade.get("result", "UNKNOWN"),
            "strategy": trade.get("strategy", "Unknown"),
            "market": trade.get("market_regime", "Unknown"),
            "pnl_percent": trade.get("pnl_percent", 0),
            "central_decision": trade.get("central_decision", {})
        })
    
    def generate_summary(self, trades: list, period: str = "WEEK") -> str:
        """Generate period summary with central decision analysis"""
        total = len(trades)
        wins = len([t for t in trades if t.get("result") == "WIN"])
        losses = len([t for t in trades if t.get("result") == "LOSS"])
        win_rate = (wins / total * 100) if total > 0 else 0
        
        total_pnl = sum(t.get("pnl_amount", t.get("pnl", 0)) for t in trades)
        avg_pnl = total_pnl / total if total > 0 else 0
        
        # 🔥 NEW: Central decision performance
        cd_trades = [t for t in trades if t.get("central_decision")]
        cd_wins = len([t for t in cd_trades if t.get("result") == "WIN"])
        cd_win_rate = (cd_wins / len(cd_trades) * 100) if cd_trades else 0
        
        # Strategy performance
        best_strategy = self._find_best_strategy(trades)
        weakness = self._find_weakness(trades)
        
        summary = f"""
📊 {period.upper()} SUMMARY
━━━━━━━━━━━━━━━━━━━━━━━━━━
TOTAL TRADES: {total}
WIN RATE: {win_rate:.1f}%
NET PnL: ₹{total_pnl:,.0f}
AVG PnL: ₹{avg_pnl:,.0f}

🏆 BEST STRATEGY: {best_strategy}
⚠️  NEED IMPROVEMENT: {weakness}

🧠 CENTRAL DECISION ANALYSIS:
   Trades with Central Decision: {len(cd_trades)}
   Win Rate: {cd_win_rate:.1f}%
   Best Central Decision: {self._find_best_cd(trades)}

🤖 AI STATUS: LEARNING MODE (Central Brain Integrated)
━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        return summary
    
    def _find_best_strategy(self, trades: list) -> str:
        """Find best performing strategy"""
        if not trades:
            return "N/A"
        
        strategy_stats = {}
        for trade in trades:
            strat = trade.get("strategy", "Unknown")
            pnl = trade.get("pnl_amount", trade.get("pnl", 0))
            
            if strat not in strategy_stats:
                strategy_stats[strat] = {"total": 0, "count": 0}
            
            strategy_stats[strat]["total"] += pnl
            strategy_stats[strat]["count"] += 1
        
        best_strat = max(
            strategy_stats.items(),
            key=lambda x: x[1]["total"] / x[1]["count"] if x[1]["count"] > 0 else 0
        )
        
        avg_pnl = best_strat[1]["total"] / best_strat[1]["count"] if best_strat[1]["count"] > 0 else 0
        return f"{best_strat[0]} (₹{avg_pnl:,.0f} avg)"
    
    def _find_weakness(self, trades: list) -> str:
        """Find area needing improvement"""
        if not trades:
            return "More data needed"
        
        losses = [t for t in trades if t.get("result") == "LOSS"]
        if not losses:
            return "No significant weakness"
        
        # Find common pattern in losses
        loss_times = [t.get("time_regime", "") for t in losses]
        most_common_time = max(set(loss_times), key=loss_times.count) if loss_times else "Unknown"
        
        loss_strategies = [t.get("strategy", "") for t in losses]
        weak_strategy = max(set(loss_strategies), key=loss_strategies.count) if loss_strategies else "Unknown"
        
        return f"{weak_strategy} in {most_common_time}"
    
    def _find_best_cd(self, trades: list) -> str:
        """Find best performing central decision type"""
        if not trades:
            return "N/A"
        
        cd_stats = {}
        for trade in trades:
            cd = trade.get("central_decision", {}).get("decision", "UNKNOWN")
            pnl = trade.get("pnl_amount", trade.get("pnl", 0))
            win = trade.get("result") == "WIN"
            
            if cd not in cd_stats:
                cd_stats[cd] = {"total": 0, "count": 0, "wins": 0}
            
            cd_stats[cd]["total"] += pnl
            cd_stats[cd]["count"] += 1
            if win:
                cd_stats[cd]["wins"] += 1
        
        best_cd = max(
            cd_stats.items(),
            key=lambda x: x[1]["wins"] / x[1]["count"] if x[1]["count"] > 0 else 0
        )
        
        win_rate = (best_cd[1]["wins"] / best_cd[1]["count"] * 100) if best_cd[1]["count"] > 0 else 0
        return f"{best_cd[0]} ({win_rate:.0f}% win rate)"