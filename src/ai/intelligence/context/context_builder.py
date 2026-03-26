# ai/intelligence/context/context_builder.py

import sys
import os
import time  # 🔥 FIX 3: Added time import

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from datetime import datetime

class ContextBuilder:
    """
    Builds trading context for decision making
    🔥 FIXED: build_context method now handles None values gracefully
    🔥 NEW: build_full_context method for complete trading context
    """
    
    def __init__(self):
        print("✅ ContextBuilder initialized")
    
    # 🔥 FIX 3: Added build_context method with None handling
    def build_context(self, symbol=None, price_data=None):
        """
        Simple context builder for basic price data
        Args:
            symbol: Trading symbol (e.g., "NIFTY", "GOLD") - defaults to "UNKNOWN"
            price_data: Price data (can be dict or float) - defaults to empty dict
        Returns:
            dict: Basic context with symbol, price, timestamp
        """
        # 🔥 FIX: Handle None values gracefully
        if symbol is None:
            symbol = "UNKNOWN"
        
        if price_data is None:
            price_data = {}
        
        # Handle different price_data types
        if isinstance(price_data, dict):
            # If price_data is already a dict, extract price or use as is
            price = price_data.get("price") or price_data.get("ltp") or price_data.get("spot") or 0
        else:
            # If price_data is a number, use it directly
            try:
                price = float(price_data) if price_data else 0
            except (ValueError, TypeError):
                price = 0
        
        return {
            "symbol": symbol,
            "price": price,
            "price_data": price_data,  # Keep original for reference
            "timestamp": time.time(),
            "datetime": datetime.now().isoformat(),
            "source": "context_builder.build_context"
        }
    
    # ======================================================================
    # 🔥 NEW: FULL CONTEXT BUILDER - COMPLETE TRADING CONTEXT
    # ======================================================================
    def build_full_context(self, raw_data: dict, news_data=None):
        """
        🔥 NEW METHOD: Build complete trading context with all data
        Args:
            raw_data: Raw data from adapter (spot, ohlc, option_chain, etc.)
            news_data: News data from news engine
        Returns:
            dict: Complete context for AI decision making
        """
        import time
        
        ctx = dict(raw_data) if raw_data else {}
        
        # ==============================================================
        # BASIC MARKET DATA
        # ==============================================================
        ctx["symbol"] = raw_data.get("symbol", "UNKNOWN")
        ctx["spot"] = raw_data.get("spot", 0)
        ctx["ohlc"] = raw_data.get("ohlc", {})
        ctx["timestamp"] = time.time()
        ctx["datetime"] = datetime.now().isoformat()
        
        # ==============================================================
        # OPTION CHAIN DATA
        # ==============================================================
        ctx["option_chain"] = raw_data.get("option_chain", [])
        ctx["chain"] = raw_data.get("chain", [])  # Alias for option_chain
        ctx["pcr"] = raw_data.get("pcr")
        ctx["iv"] = raw_data.get("iv")
        ctx["straddle"] = raw_data.get("straddle")
        ctx["oi_flow"] = raw_data.get("oi_flow")
        ctx["market_imbalance"] = raw_data.get("market_imbalance", 0)
        ctx["flow"] = raw_data.get("flow", 0)
        
        # ==============================================================
        # EXPIRY INFO
        # ==============================================================
        ctx["expiry"] = raw_data.get("expiry")
        ctx["days_to_expiry"] = raw_data.get("days_to_expiry", 999)
        
        # ==============================================================
        # 🔥 MARKET TREND (CRITICAL FOR DECISION MAKING)
        # ==============================================================
        ohlc = ctx["ohlc"] if ctx["ohlc"] else {}
        open_price = ohlc.get("open", 0)
        spot = ctx["spot"] or 0
        high = ohlc.get("high", spot)
        low = ohlc.get("low", spot)
        
        # Calculate change percentage
        change_pct = ((spot - open_price) / open_price * 100) if open_price and open_price > 0 else 0
        
        # Calculate daily range
        daily_range = high - low if high > 0 and low > 0 else 0
        range_pct = (daily_range / spot * 100) if spot > 0 else 0
        
        ctx["market_trend"] = {
            "percent": round(change_pct, 2),
            "direction": "BULLISH" if change_pct > 0 else "BEARISH" if change_pct < 0 else "NEUTRAL",
            "strength": min(abs(change_pct) / 2, 1.0),  # 0-1 scale
            "daily_range": round(daily_range, 2),
            "range_percent": round(range_pct, 2),
            "high": high,
            "low": low,
            "open": open_price,
            "close": spot
        }
        
        # ==============================================================
        # VOLATILITY REGIME
        # ==============================================================
        straddle = ctx.get("straddle", 0)
        if straddle > 500:
            volatility_regime = "HIGH"
        elif straddle > 200:
            volatility_regime = "MEDIUM"
        else:
            volatility_regime = "LOW"
        
        ctx["volatility_regime"] = raw_data.get("volatility_regime", volatility_regime)
        
        # ==============================================================
        # MOMENTUM
        # ==============================================================
        momentum = raw_data.get("momentum", 0)
        ctx["momentum"] = momentum
        ctx["momentum_direction"] = "UP" if momentum > 0 else "DOWN" if momentum < 0 else "NEUTRAL"
        
        # ==============================================================
        # 🔥 NEWS DATA (If provided)
        # ==============================================================
        if news_data:
            ctx["news"] = news_data
            ctx["news_sentiment"] = news_data.get("sentiment", "NEUTRAL")
            ctx["news_impact"] = news_data.get("impact", 0)
        else:
            ctx["news"] = {}
            ctx["news_sentiment"] = "NEUTRAL"
            ctx["news_impact"] = 0
        
        # ==============================================================
        # ACTIVE STRIKES COUNT
        # ==============================================================
        chain = ctx.get("option_chain", []) or ctx.get("chain", [])
        ctx["active_strikes"] = len(chain)
        
        # ==============================================================
        # AI READY FLAG
        # ==============================================================
        ctx["ai_ready"] = (
            ctx["active_strikes"] >= 12 and
            ctx["pcr"] is not None and
            ctx["straddle"] is not None and
            ctx["straddle"] > 50 and
            ctx.get("pcr", 0) > 0.3
        )
        
        # ==============================================================
        # SESSION DETECTION
        # ==============================================================
        ctx["session"] = self.get_session()
        
        # ==============================================================
        # SEGMENT DETECTION
        # ==============================================================
        ctx["segment"] = self.detect_segment(ctx)
        
        # ==============================================================
        # CHAIN COMPLETION (If available)
        # ==============================================================
        ctx["chain_completion"] = raw_data.get("chain_completion", 
                                              min(ctx["active_strikes"] / 50 * 100, 100))
        
        print(f"✅ Full context built for {ctx['symbol']}")
        print(f"   Spot: {ctx['spot']:.2f} | Trend: {ctx['market_trend']['direction']} ({ctx['market_trend']['percent']:+.2f}%)")
        print(f"   Active Strikes: {ctx['active_strikes']} | PCR: {ctx['pcr']} | AI Ready: {ctx['ai_ready']}")
        
        return ctx
    
    # ======================================================================
    # EXISTING METHODS (Preserved for backward compatibility)
    # ======================================================================
    
    def build_index_context(self, raw_data: dict) -> dict:
        """Build context for index instruments"""
        ctx = dict(raw_data)
        ctx["segment"] = "INDEX_FNO"
        
        # Add expiry info if available
        if "expiry_date" in raw_data:
            ctx["expiry_type"] = self._classify_expiry(raw_data["expiry_date"])
        else:
            ctx["expiry_type"] = "UNKNOWN"
        
        ctx["is_expiry_day"] = raw_data.get("is_expiry_day", False)
        ctx["timestamp"] = datetime.now().isoformat()
        
        return ctx
    
    def _classify_expiry(self, expiry_date):
        """Classify expiry type"""
        try:
            if not expiry_date:
                return "UNKNOWN"
            
            # Convert to datetime if string
            if isinstance(expiry_date, str):
                from datetime import datetime as dt
                expiry = dt.strptime(expiry_date, "%Y-%m-%d")
            else:
                expiry = expiry_date
            
            # Get current date
            today = datetime.now()
            
            # Calculate days to expiry
            days_to_expiry = (expiry - today).days
            
            if days_to_expiry <= 0:
                return "EXPIRY_TODAY"
            elif days_to_expiry <= 7:
                return "WEEKLY"
            else:
                return "MONTHLY"
                
        except Exception as e:
            print(f"❌ Error classifying expiry: {e}")
            return "UNKNOWN"
    
    def detect_segment(self, context: dict) -> str:
        """Detect market segment"""
        instrument = str(context.get("instrument_type", "")).lower()
        symbol = str(context.get("symbol", "")).lower()
        
        # Index detection
        index_symbols = ["nifty", "banknifty", "finnifty", "sensex", "nifty50"]
        if any(index in symbol for index in index_symbols):
            return "INDEX_FNO"
        
        # FNO detection
        if instrument.endswith("fut") or instrument.endswith("opt"):
            if context.get("is_index", False):
                return "INDEX_FNO"
            return "EQUITY_FNO"
        
        # Commodity detection
        commodity_symbols = ["gold", "silver", "crude", "naturalgas", "copper", "zinc"]
        if any(commodity in symbol for commodity in commodity_symbols):
            return "COMMODITY_FNO"
        
        # Equity detection
        equity_indicators = ["eq", "equity", "stock"]
        if any(indicator in instrument for indicator in equity_indicators):
            return "EQUITY"
        
        return "UNKNOWN"
    
    def get_session(self):
        """Get current market session"""
        now = datetime.now()
        hour = now.hour
        
        # Indian market sessions
        if 9 <= hour < 10:
            return "OPENING"
        elif 10 <= hour < 11:
            return "MORNING"
        elif 11 <= hour < 13:
            return "MID_DAY"
        elif 13 <= hour < 15:
            return "AFTERNOON"
        elif hour == 15:
            return "CLOSING"
        elif 19 <= hour < 23:
            return "GLOBAL"
        else:
            return "OFF_MARKET"
    
    def build_complete_context(self, symbol: str, market_data: dict, mode: str = "LIVE") -> dict:
        """Build complete trading context"""
        try:
            print(f"📋 Building context for {symbol}...")
            
            # Basic context
            context = {
                "symbol": symbol,
                "mode": mode,
                "timestamp": datetime.now().isoformat(),
                "session": self.get_session(),
                
                # Market data
                "price": market_data.get("price", 0),
                "open": market_data.get("open", 0),
                "high": market_data.get("high", 0),
                "low": market_data.get("low", 0),
                "close": market_data.get("close", 0),
                "volume": market_data.get("volume", 0),
                "vwap": market_data.get("vwap", 0),
                "change": market_data.get("change", 0),
                "percent_change": market_data.get("percent_change", 0),
                
                # Volatility
                "volatility": market_data.get("volatility", 0),
                "atr": market_data.get("atr", 0),
                
                # Indicators
                "rsi": market_data.get("rsi", 50),
                "macd": market_data.get("macd", 0),
                "sma_20": market_data.get("sma_20", 0),
                "sma_50": market_data.get("sma_50", 0),
                "ema_12": market_data.get("ema_12", 0),
                "ema_26": market_data.get("ema_26", 0),
                
                # Market state
                "trend": market_data.get("trend", "SIDEWAYS"),
                "trend_strength": market_data.get("trend_strength", 0.5),
                "market_phase": market_data.get("market_phase", "NORMAL"),
            }
            
            # Detect segment
            context["segment"] = self.detect_segment(context)
            
            # Add expiry info for FNO
            if context["segment"] in ["INDEX_FNO", "EQUITY_FNO"]:
                expiry_info = self._get_expiry_info(symbol, market_data)
                context.update(expiry_info)
            
            print(f"✅ Context built: {context['segment']} | Session: {context['session']}")
            return context
            
        except Exception as e:
            print(f"❌ Error building context: {e}")
            # Return minimal context
            return {
                "symbol": symbol,
                "mode": mode,
                "timestamp": datetime.now().isoformat(),
                "session": self.get_session(),
                "segment": "UNKNOWN",
                "error": str(e)
            }
    
    def _get_expiry_info(self, symbol: str, market_data: dict) -> dict:
        """Get expiry information for FNO instruments"""
        try:
            # This is a simplified version
            # In real implementation, fetch from market data
            
            from datetime import datetime, timedelta
            
            # Calculate next Thursday (NSE expiry)
            today = datetime.now()
            days_ahead = 3 - today.weekday()  # 3 = Thursday
            if days_ahead <= 0:  # Target day already happened this week
                days_ahead += 7
            
            next_thursday = today + timedelta(days=days_ahead)
            days_to_expiry = (next_thursday - today).days
            
            expiry_info = {
                "expiry_date": next_thursday.strftime("%Y-%m-%d"),
                "days_to_expiry": days_to_expiry,
                "expiry_type": "WEEKLY" if days_to_expiry <= 7 else "MONTHLY",
                "is_expiry_day": days_to_expiry == 0
            }
            
            return expiry_info
            
        except Exception as e:
            print(f"❌ Error getting expiry info: {e}")
            return {
                "expiry_date": None,
                "days_to_expiry": 999,
                "expiry_type": "UNKNOWN",
                "is_expiry_day": False
            }
    
    def update_context_with_trade(self, context: dict, trade_data: dict) -> dict:
        """Update context with trade information"""
        updated = dict(context)
        
        # Add trade info
        updated["last_trade"] = {
            "action": trade_data.get("action"),
            "quantity": trade_data.get("quantity"),
            "price": trade_data.get("price"),
            "timestamp": trade_data.get("timestamp"),
            "pnl": trade_data.get("pnl", 0)
        }
        
        # Update confidence based on recent trades
        if "trade_history" not in updated:
            updated["trade_history"] = []
        
        updated["trade_history"].append(trade_data)
        
        # Keep only last 10 trades
        if len(updated["trade_history"]) > 10:
            updated["trade_history"] = updated["trade_history"][-10:]
        
        return updated


# ======================================================================
# HELPER FUNCTIONS FOR BACKWARD COMPATIBILITY
# ======================================================================

def build_index_context(raw: dict) -> dict:
    """Legacy function for backward compatibility"""
    builder = ContextBuilder()
    return builder.build_index_context(raw)

def detect_segment(context: dict) -> str:
    """Legacy function for backward compatibility"""
    builder = ContextBuilder()
    return builder.detect_segment(context)

def build_context(symbol, market_data, option_chain=None, mode="LIVE"):
    """Legacy function for backward compatibility"""
    builder = ContextBuilder()
    
    # Build basic context
    context = builder.build_complete_context(symbol, market_data, mode)
    
    # Add option chain data if provided
    if option_chain:
        context["option_chain"] = option_chain
        
        # Analyze option chain
        try:
            from ai.intelligence.options.option_chain_observer import OptionChainObserver
            chain_analyzer = OptionChainObserver(option_chain)
            chain_analysis = chain_analyzer.analyze()
            context["chain_analysis"] = chain_analysis
            
            # Add expiry type
            if "nearest_expiry" in chain_analysis:
                expiry_type = builder._classify_expiry(chain_analysis["nearest_expiry"])
                context["expiry_type"] = expiry_type
                context["days_to_expiry"] = chain_analysis.get("days_to_expiry", 999)
                
        except ImportError:
            print("⚠️ OptionChainObserver not available")
        except Exception as e:
            print(f"❌ Error analyzing option chain: {e}")
    
    # Add news context
    try:
        from ai.intelligence.context.live_news_context_engine import LiveNewsContextEngine
        news_engine = LiveNewsContextEngine()
        news_ctx = news_engine.build()
        context["news"] = news_ctx
    except ImportError:
        context["news"] = {"status": "NOT_AVAILABLE"}
    except Exception as e:
        context["news"] = {"error": str(e)}
    
    print(f"✅ Complete context built for {symbol}")
    return context


# ======================================================================
# NEW: build_full_context helper (for backward compatibility)
# ======================================================================

def build_full_context(raw_data: dict, news_data=None) -> dict:
    """
    🔥 NEW: Helper function for backward compatibility
    Args:
        raw_data: Raw data from adapter
        news_data: News data from news engine
    Returns:
        dict: Complete trading context
    """
    builder = ContextBuilder()
    return builder.build_full_context(raw_data, news_data)


# ======================================================================
# TESTING
# ======================================================================

if __name__ == "__main__":
    # Test the context builder
    builder = ContextBuilder()
    
    print("\n🔍 Testing new build_full_context method:")
    
    # Test data
    test_raw_data = {
        "symbol": "NIFTY",
        "spot": 23306.45,
        "ohlc": {
            "open": 23064.40,
            "high": 23465.35,
            "low": 23063.20,
            "close": 23306.45,
            "change": 394.05,
            "per_change": 1.72
        },
        "pcr": 1.263,
        "iv": 0.2267,
        "straddle": 553.05,
        "flow": -68923205,
        "market_imbalance": -0.116,
        "momentum": 12.5,
        "expiry": "2026-03-30",
        "days_to_expiry": 4,
        "chain_completion": 43.3,
        "option_chain": [
            {"strike": 23300, "type": "CE", "ltp": 284.55, "volume": 81807050, "oi": 1000},
            {"strike": 23300, "type": "PE", "ltp": 268.50, "volume": 76205545, "oi": 1000}
        ]
    }
    
    # Test news data
    test_news = {
        "sentiment": "POSITIVE",
        "impact": 0.15,
        "headlines": ["FIIs net buyers", "Global markets up"]
    }
    
    # Build full context
    full_ctx = builder.build_full_context(test_raw_data, test_news)
    
    print(f"\n📊 Full Context Result:")
    print(f"   Symbol: {full_ctx['symbol']}")
    print(f"   Spot: {full_ctx['spot']:.2f}")
    print(f"   Market Trend: {full_ctx['market_trend']['direction']} ({full_ctx['market_trend']['percent']:+.2f}%)")
    print(f"   PCR: {full_ctx['pcr']}")
    print(f"   Straddle: {full_ctx['straddle']}")
    print(f"   Active Strikes: {full_ctx['active_strikes']}")
    print(f"   AI Ready: {full_ctx['ai_ready']}")
    print(f"   News Sentiment: {full_ctx['news_sentiment']}")
    print(f"   Session: {full_ctx['session']}")
    print(f"   Segment: {full_ctx['segment']}")
    
    # Test simple build_context
    print("\n🔍 Testing simple build_context:")
    simple_ctx = builder.build_context()
    print(f"   Simple context: {simple_ctx}")
    
    print("\n🎯 Context Builder Test Complete!")