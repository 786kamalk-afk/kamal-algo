# strategy_brain/entry_exit_planner.py

class EntryExitPlanner:
    """
    🧠 MASTER-GRADE ENTRY / EXIT LOGIC
    Converts selected strike + market structure into executable trade plan
    
    AI KYA SOCHTA HAI YAHAN?
    ❌ Fixed % SL nahi
    ❌ Blind RR nahi
    ✅ ATR + liquidity + strategy-specific logic
    ✅ Scalping ≠ Swing ≠ Premium selling
    """

    def plan(self, premium, strategy):
        """
        Legacy method for backward compatibility
        """
        if strategy == "ATM_OPTION_BUY":
            return {
                "entry": premium,
                "stop_loss": premium * 0.65,
                "target_1": premium * 1.5,
                "target_2": premium * 2.0,
                "trail_after": premium * 1.4
            }

        if strategy in ["CREDIT_SPREAD", "IRON_CONDOR", "SHORT_STRANGLE"]:
            return {
                "entry": premium,
                "max_loss": premium * 2.5,
                "profit_book": premium * 0.5,
                "time_exit": "3_DAYS_BEFORE_EXPIRY"
            }

        return {}
    
    def build_plan(self, context, strike, strategy):
        """
        🧠 MASTER-GRADE ENTRY / EXIT LOGIC
        Builds comprehensive trade plan with ATR + liquidity awareness
        """
        price = context.get("option_price", 100)
        atr = context.get("option_atr", price * 0.25)
        liquidity = context.get("liquidity", "NORMAL")
        expiry_near = context.get("expiry_near", False)
        volatility = context.get("volatility", "NORMAL")
        time_of_day = context.get("time_of_day", "REGULAR")
        
        plan = {
            "strategy": strategy,
            "strike": strike,
            "market_condition": context.get("market_condition", "NORMAL")
        }
        
        # ---------- 🎯 ENTRY LOGIC ----------
        if strategy in ["ATM_SCALP", "INTRADAY_SCALP", "ATM_OPTION_SCALP"]:
            entry = price
            stop = round(price - atr * 0.6, 1)
            t1 = round(price + atr * 0.8, 1)
            t2 = round(price + atr * 1.5, 1)
            
            plan.update({
                "entry_type": "IMMEDIATE_AT_MARKET",
                "entry_condition": "CONFIRMATION_CANDLE_CLOSE",
                "max_entry_delay": "2_MINUTES",
                "reasoning": "Scalping requires immediate execution"
            })
            
        elif strategy == "DIRECTIONAL_CALL_PUT":
            entry = price
            stop = round(price * 0.65, 1)   # premium protection
            t1 = round(price * 1.6, 1)
            t2 = round(price * 2.3, 1)
            
            plan.update({
                "entry_type": "LIMITED_AT_MARKET",
                "entry_condition": "TREND_CONFIRMATION",
                "max_entry_delay": "5_MINUTES",
                "reasoning": "Directional trade - wait for trend confirmation"
            })
            
        elif strategy == "IRON_CONDOR":
            entry = "SELL_AT_MARKET"
            stop = "DEFINED_BY_WINGS"
            t1 = "50% CREDIT"
            t2 = "EXIT_BEFORE_EXPIRY"
            
            plan.update({
                "entry_type": "SELL_AT_BID",
                "entry_condition": "MID_LIQUIDITY_HOURS",
                "max_entry_delay": "15_MINUTES",
                "reasoning": "Premium selling - execute at favorable bid"
            })
            
        elif strategy == "BULL_CALL_SPREAD":
            entry = price
            stop = round(price * 0.5, 1)    # Defined risk already
            t1 = round(price * 1.8, 1)
            t2 = round(price * 2.5, 1)
            
            plan.update({
                "entry_type": "LIMIT_AT_PREMIUM",
                "entry_condition": "SPREAD_IN_RANGE",
                "max_entry_delay": "10_MINUTES",
                "reasoning": "Debit spread - enter at fair premium"
            })
            
        elif strategy == "SHORT_STRANGLE":
            entry = "SELL_AT_MARKET"
            stop = price * 3.0  # Premium received * 3
            t1 = "50% CREDIT"
            t2 = "80% CREDIT"
            
            plan.update({
                "entry_type": "SELL_AT_ASK",
                "entry_condition": "HIGH_IV_ENVIRONMENT",
                "max_entry_delay": "30_MINUTES",
                "reasoning": "Strangle - sell when IV is high"
            })
            
        else:
            return {
                "decision": "NO_TRADE",
                "reason": f"Strategy '{strategy}' not supported for planning",
                "confidence": 0.0
            }
        
        # ---------- 🔒 SAFETY ADJUSTMENTS ----------
        if liquidity == "LOW":
            t1 = round((entry + stop) / 2, 1) if isinstance(t1, (int, float)) else "50%_QUICK_EXIT"
            t2 = t1
            plan["liquidity_warning"] = "Low liquidity - reduced targets"
            plan["size_multiplier"] = 0.5  # Half position size
        
        if expiry_near:
            # Tighten stops near expiry
            if isinstance(stop, (int, float)) and isinstance(entry, (int, float)):
                stop = entry * 0.8  # 20% stop instead of 35%
            plan["expiry_adjustment"] = "TIGHT_STOPS_NEAR_EXPIRY"
            plan["max_holding"] = "END_OF_DAY"
        
        if volatility == "HIGH":
            # Wider stops in high volatility
            if isinstance(stop, (int, float)) and isinstance(entry, (int, float)):
                stop = entry * 0.6  # 40% stop instead of 35%
            plan["volatility_adjustment"] = "WIDER_STOPS_HIGH_VOL"
        
        if time_of_day == "OPENING":
            plan["entry_timing"] = "WAIT_30_MINUTES_AFTER_OPEN"
        elif time_of_day == "CLOSING":
            plan["entry_timing"] = "AVOID_LAST_30_MINUTES"
        
        # ---------- 📊 RISK-REWARD CALCULATION ----------
        if all(isinstance(x, (int, float)) for x in [entry, stop, t2]):
            rr_ratio = round((t2 - entry) / (entry - stop), 2)
        else:
            rr_ratio = "N/A"
        
        # ---------- 🎯 FINAL PLAN ----------
        final_plan = {
            "entry": entry,
            "stop_loss": stop,
            "target_1": t1,
            "target_2": t2,
            "risk_reward_ratio": rr_ratio,
            **plan
        }
        
        # Add trader language summary
        final_plan["trader_summary"] = self._generate_trader_summary(final_plan)
        
        return final_plan
    
    def _generate_trader_summary(self, plan):
        """
        Generate trader-friendly summary
        🧪 REAL OUTPUT (TRADER LANGUAGE)
        """
        entry = plan.get("entry", "N/A")
        stop = plan.get("stop_loss", "N/A")
        t1 = plan.get("target_1", "N/A")
        t2 = plan.get("target_2", "N/A")
        rr = plan.get("risk_reward_ratio", "N/A")
        
        summary = [
            f"🎯 ENTRY: ₹{entry}" if isinstance(entry, (int, float)) else f"🎯 ENTRY: {entry}",
            f"🛑 STOP: ₹{stop}" if isinstance(stop, (int, float)) else f"🛑 STOP: {stop}",
            f"✅ T1: ₹{t1} (BOOK 50%)" if isinstance(t1, (int, float)) else f"✅ T1: {t1}",
            f"🚀 T2: ₹{t2} (TRAIL SL)" if isinstance(t2, (int, float)) else f"🚀 T2: {t2}",
            f"📊 R:R = {rr}x" if isinstance(rr, (int, float)) else f"📊 R:R = {rr}"
        ]
        
        # Add strategy-specific notes
        strategy = plan.get("strategy", "")
        if "SCALP" in strategy:
            summary.append("⚡ SCALPING: Quick in & out")
        elif "DIRECTIONAL" in strategy:
            summary.append("📈 DIRECTIONAL: Ride the trend")
        elif "IRON" in strategy or "STRANGLE" in strategy:
            summary.append("🕰️ THETA PLAY: Time decay works for you")
        
        return "\n".join(summary)
    
    def validate_plan(self, plan):
        """
        🔒 HARD RULES (LOCKED)
        Validate trade plan against hard rules
        """
        errors = []
        warnings = []
        
        # Rule 1: SL mandatory
        if plan.get("stop_loss") in [None, "N/A", ""]:
            errors.append("SL mandatory - missing stop loss")
        
        # Rule 2: Positive R:R check
        rr = plan.get("risk_reward_ratio")
        if isinstance(rr, (int, float)) and rr < 1.5:
            warnings.append(f"Low R:R ({rr}x) - consider better setup")
        
        # Rule 3: T1 partial booking check
        if plan.get("target_1") in [None, "N/A", ""]:
            warnings.append("T1 missing - partial booking recommended")
        
        # Rule 4: SL hit = no revenge
        # (This is behavioral - tracked separately)
        
        # Rule 5: Expiry day = tight rules
        if plan.get("expiry_near"):
            if plan.get("max_holding") != "END_OF_DAY":
                warnings.append("Expiry day - reduce holding time")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "passed_rules": [
                "SL mandatory - PASS" if "SL mandatory" not in errors else "SL mandatory - FAIL",
                "T1 partial booking - PASS" if "T1 missing" not in warnings else "T1 partial booking - WARN",
                "R:R > 1.5 - PASS" if isinstance(rr, (int, float)) and rr >= 1.5 else "R:R > 1.5 - WARN",
                "Expiry rules - PASS" if "Expiry day" not in warnings else "Expiry rules - WARN"
            ]
        }
    
    def get_execution_rules(self, plan):
        """
        Get specific execution rules for this plan
        """
        strategy = plan.get("strategy", "")
        
        rules = {
            "general": [
                "SL mandatory - no exception",
                "T1 pe partial booking - mandatory",
                "SL hit = no revenge trade",
                "Follow plan - no emotional override"
            ]
        }
        
        if "SCALP" in strategy:
            rules["strategy_specific"] = [
                "Max holding: 30 minutes",
                "Exit if no momentum in 10 minutes",
                "Small size only",
                "No averaging down"
            ]
        elif "DIRECTIONAL" in strategy:
            rules["strategy_specific"] = [
                "Hold until T1 or SL",
                "Trail after T1 hit",
                "Consider adding at T1 if strong trend",
                "Weekly expiry preferred"
            ]
        elif "IRON" in strategy or "STRANGLE" in strategy:
            rules["strategy_specific"] = [
                "Exit at 50% credit or 21 DTE",
                "No adjustment if tested",
                "Size based on buying power",
                "Avoid earnings week"
            ]
        
        return rules