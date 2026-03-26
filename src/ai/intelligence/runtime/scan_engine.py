# scan_engine.py (FINAL WITH ALL INTELLIGENCE LAYERS + BOSS RISK ENGINE)
"""
🔥 SCAN ENGINE - FINAL WITH ALL INTELLIGENCE LAYERS
✅ Central Context extraction
✅ Chain Observer integration  
✅ Expiry Intelligence integration
✅ Market Edge Intelligence integration
✅ Data Completeness tracking
✅ All 4 enrichment layers connected
✅ BOSS RISK ENGINE integrated
✅ FINAL CALL FLOW: Central Brain → Money Brain → Risk Engine → TRADE
"""

from datetime import datetime, time as dt_time, timedelta
import random
import sys
import os
import math
import time as time_module
import numpy as np
from typing import Dict, Any, List, Optional
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger("ScanEngine")

# Add project root to path for config import
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))

try:
    from config.trading_config import (
        INDEX_EDGE_THRESHOLD,
        COMMODITY_EDGE_THRESHOLD,
        OPTIONS_EDGE_THRESHOLD,
        BANKNIFTY_LIVE_THRESHOLD,
        ENABLE_LIVE_DATA
    )
    CONFIG_LOADED = True
    print(f"✅ Config loaded | Index: {INDEX_EDGE_THRESHOLD}, BankNifty Live: {BANKNIFTY_LIVE_THRESHOLD}")
except ImportError:
    print("⚠️ Config not found - using defaults")
    CONFIG_LOADED = False
    INDEX_EDGE_THRESHOLD = 0.48
    COMMODITY_EDGE_THRESHOLD = 0.30
    OPTIONS_EDGE_THRESHOLD = 0.35
    BANKNIFTY_LIVE_THRESHOLD = 0.45
    ENABLE_LIVE_DATA = True

# 🔥🔥🔥 IMPORT CENTRAL DECISION BRAIN
try:
    from src.ai.intelligence.central_decision_brain import CentralDecisionBrain
    CENTRAL_BRAIN_AVAILABLE = True
    print("✅✅✅✅✅✅✅ CentralDecisionBrain imported (MASTER INTELLIGENCE)")
except ImportError as e:
    print(f"⚠️ CentralDecisionBrain not available: {e}")
    CENTRAL_BRAIN_AVAILABLE = False
    CentralDecisionBrain = None

# 🔥🔥🔥 IMPORT EXPIRY STRATEGY FILTER - PSYCHOLOGY FIREWALL
try:
    from src.ai.intelligence.options.expiry_strategy_filter import (
        ExpiryStrategyEligibilityFilter,
        StrategyEligibility,
        check_trade_eligibility
    )
    EXPIRY_FILTER_AVAILABLE = True
    print("✅✅✅ ExpiryStrategyFilter imported (PSYCHOLOGY FIREWALL)")
except ImportError as e:
    print(f"⚠️ ExpiryStrategyFilter not available: {e}")
    EXPIRY_FILTER_AVAILABLE = False
    ExpiryStrategyEligibilityFilter = None
    StrategyEligibility = None

# 🔥🔥🔥 IMPORT GAMMA EXPOSURE ENGINE - MASTER INTELLIGENCE
try:
    from src.ai.intelligence.options.gamma_exposure_engine import gamma_engine, GammaRegime
    GAMMA_ENGINE_AVAILABLE = True
    print("✅✅✅ Gamma Exposure Engine imported (MASTER INTELLIGENCE)")
except ImportError as e:
    print(f"⚠️ Gamma Exposure Engine not available: {e}")
    GAMMA_ENGINE_AVAILABLE = False
    gamma_engine = None
    GammaRegime = None

# 🔥 IMPORT OptionsMoneyBrain
try:
    from src.ai.intelligence.options.options_money_brain import OptionsMoneyBrain, options_money_brain as singleton_brain
    OPTIONS_BRAIN_AVAILABLE = True
    print("✅ OptionsMoneyBrain imported")
except ImportError as e:
    print(f"⚠️ OptionsMoneyBrain not available: {e}")
    OPTIONS_BRAIN_AVAILABLE = False
    OptionsMoneyBrain = None
    singleton_brain = None

# 🔥 IMPORT Strategy Brain
try:
    from src.ai.intelligence.strategy_brain.master_strategy_orchestrator import MasterStrategyOrchestrator
    STRATEGY_BRAIN_AVAILABLE = True
    print("✅ MasterStrategyOrchestrator imported")
except ImportError as e:
    print(f"⚠️ MasterStrategyOrchestrator not available: {e}")
    STRATEGY_BRAIN_AVAILABLE = False
    MasterStrategyOrchestrator = None

# 🔥 IMPORT Options Intelligence Engines
try:
    from src.ai.intelligence.options.market_intent_engine import MarketIntentEngine
    from src.ai.intelligence.options.volume_build_up_detector import VolumeBuildUpDetector
    from src.ai.intelligence.options.false_breakout_detector import FalseBreakoutDetector
    from src.ai.intelligence.options.intraday_micro_timing_engine import IntradayMicroTimingEngine
    from src.ai.intelligence.options.expiry_day_playbook_engine import ExpiryDayPlaybookEngine
    from src.ai.intelligence.options.strike_migration_tracker import StrikeMigrationTracker
    OPTIONS_INTELLIGENCE_AVAILABLE = True
    print("✅ Options Intelligence Engines imported")
except ImportError as e:
    print(f"⚠️ Options Intelligence Engines not available: {e}")
    OPTIONS_INTELLIGENCE_AVAILABLE = False
    MarketIntentEngine = None
    VolumeBuildUpDetector = None
    FalseBreakoutDetector = None
    IntradayMicroTimingEngine = None
    ExpiryDayPlaybookEngine = None
    StrikeMigrationTracker = None

# 🔥 IMPORT Fusion Engine
try:
    from src.ai.fusion_engine.trading_engine import EnhancedTradingEngine
    FUSION_ENGINE_AVAILABLE = True
    print("✅ EnhancedTradingEngine imported")
except ImportError as e:
    print(f"⚠️ EnhancedTradingEngine not available: {e}")
    FUSION_ENGINE_AVAILABLE = False
    EnhancedTradingEngine = None

# 🔥 IMPORT Trade Intelligence Orchestrator
try:
    from src.ai.fusion_engine.trading_engine import TradeIntelligenceOrchestrator
    TRADE_INTELLIGENCE_AVAILABLE = True
    print("✅ TradeIntelligenceOrchestrator imported from fusion_engine")
except ImportError:
    try:
        from src.ai.intelligence.core.trade_intelligence_orchestrator import TradeIntelligenceOrchestrator
        TRADE_INTELLIGENCE_AVAILABLE = True
        print("✅ TradeIntelligenceOrchestrator imported from core")
    except ImportError:
        try:
            from src.ai.intelligence.agents.trade_intelligence_orchestrator import TradeIntelligenceOrchestrator
            TRADE_INTELLIGENCE_AVAILABLE = True
            print("✅ TradeIntelligenceOrchestrator imported from agents")
        except ImportError as e:
            print(f"⚠️ TradeIntelligenceOrchestrator not available: {e}")
            TRADE_INTELLIGENCE_AVAILABLE = False
            TradeIntelligenceOrchestrator = None

# 🔥 IMPORT LSTM Modules
try:
    from src.ai.lstm_models.base_lstm import BaseLSTM
    from src.ai.lstm_models.adaptive_lstm import AdaptiveLSTM
    from src.ai.lstm_models.inference_engine import LSTMInferenceEngine
    LSTM_AVAILABLE = True
    print("✅ LSTM modules imported")
except ImportError as e:
    print(f"⚠️ LSTM modules not available: {e}")
    LSTM_AVAILABLE = False
    BaseLSTM = None
    AdaptiveLSTM = None
    LSTMInferenceEngine = None

# Import regime detector
try:
    from src.ai.intelligence.regime.regime_detector import RegimeDetector
    REGIME_DETECTOR_AVAILABLE = True
    print("✅ RegimeDetector imported")
except ImportError:
    REGIME_DETECTOR_AVAILABLE = False
    RegimeDetector = None

# 🔥 IMPORT Quantum Engine
try:
    from src.ai.quantum.quantum_core import QuantumMarketSentiment
    QUANTUM_AVAILABLE = True
    print("✅ QuantumMarketSentiment imported")
except ImportError as e:
    print(f"⚠️ QuantumMarketSentiment not available: {e}")
    QUANTUM_AVAILABLE = False
    QuantumMarketSentiment = None

# 🔥 IMPORT Market Memory
try:
    from src.ai.intelligence.money_memory.market_memory import MarketMemory
    MARKET_MEMORY_AVAILABLE = True
    print("✅ MarketMemory imported")
except ImportError as e:
    print(f"⚠️ MarketMemory not available: {e}")
    MARKET_MEMORY_AVAILABLE = False
    MarketMemory = None

# 🔥🔥 IMPORT Order Book Depth Analyzer
try:
    from src.ai.intelligence.options.order_book_depth import OrderBookDepthAnalyzer
    ExecutionMode = None
    DEPTH_ANALYZER_AVAILABLE = True
    print("✅✅ OrderBookDepthAnalyzer imported with ExecutionMode")
except ImportError as e:
    print(f"⚠️ OrderBookDepthAnalyzer not available: {e}")
    DEPTH_ANALYZER_AVAILABLE = False
    OrderBookDepthAnalyzer = None
    ExecutionMode = None

# 🔥🔥🔥 IMPORT Option Chain Observer - PATTERN DETECTOR
try:
    from src.ai.intelligence.options.option_chain_observer import OptionChainObserver
    CHAIN_OBSERVER_AVAILABLE = True
    print("✅✅✅ OptionChainObserver imported (PATTERN DETECTOR)")
except ImportError as e:
    print(f"⚠️ OptionChainObserver not available: {e}")
    CHAIN_OBSERVER_AVAILABLE = False
    OptionChainObserver = None

# 🔥🔥🔥🔥 IMPORT Institutional Liquidity Engine
try:
    from src.ai.intelligence.options.institutional_liquidity_engine import InstitutionalLiquidityEngine
    LIQUIDITY_ENGINE_AVAILABLE = True
    print("✅✅✅✅ InstitutionalLiquidityEngine imported (SMART MONEY TRACKER)")
except ImportError as e:
    print(f"⚠️ InstitutionalLiquidityEngine not available: {e}")
    LIQUIDITY_ENGINE_AVAILABLE = False
    InstitutionalLiquidityEngine = None

# 🔥🔥🔥🔥🔥 IMPORT Strike Gravity Engine
try:
    from src.ai.intelligence.options.strike_gravity_engine import StrikeGravityEngine
    GRAVITY_ENGINE_AVAILABLE = True
    print("✅✅✅✅✅ StrikeGravityEngine imported (STRIKE ATTRACTION)")
except ImportError as e:
    print(f"⚠️ StrikeGravityEngine not available: {e}")
    GRAVITY_ENGINE_AVAILABLE = False
    StrikeGravityEngine = None

# 🔥🔥🔥🔥🔥🔥 IMPORT Instrument Master Resolver - NEW
try:
    from src.ai.execution.instrument_master_resolver import InstrumentMasterResolver
    INSTRUMENT_RESOLVER_AVAILABLE = True
    print("✅✅✅✅✅✅ InstrumentMasterResolver imported (MASTER INSTRUMENT DATA)")
except ImportError as e:
    print(f"⚠️ InstrumentMasterResolver not available: {e}")
    INSTRUMENT_RESOLVER_AVAILABLE = False
    InstrumentMasterResolver = None

# 🔥🔥🔥🔥🔥🔥🔥 IMPORT Option Price Validator
try:
    from src.ai.intelligence.options.option_price_validator import OptionPriceValidator
    PRICE_VALIDATOR_AVAILABLE = True
    print("✅✅✅✅✅✅✅ OptionPriceValidator imported (PRICE VALIDATION)")
except ImportError as e:
    print(f"⚠️ OptionPriceValidator not available: {e}")
    PRICE_VALIDATOR_AVAILABLE = False
    OptionPriceValidator = None

# 🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥 IMPORT BOSS RISK ENGINE - FINAL LAYER
try:
    from src.ai.risk.boss_risk_engine import BossRiskEngine
    RISK_ENGINE_AVAILABLE = True
    print("✅✅✅✅✅✅✅✅✅✅ BossRiskEngine imported (FINAL RISK LAYER)")
except ImportError as e:
    print(f"⚠️ BossRiskEngine not available: {e}")
    RISK_ENGINE_AVAILABLE = False
    BossRiskEngine = None

# Import strike selector
try:
    from src.ai.intelligence.options.options_strike_selector import strike_selector
    STRIKE_SELECTOR_AVAILABLE = True
    print("✅ Strike selector imported")
except ImportError:
    print("⚠️ Strike selector not available")
    STRIKE_SELECTOR_AVAILABLE = False

# Import expiry governor
try:
    from src.ai.intelligence.risk.expiry_governor import ExpiryGovernor
    EXPIRY_GOVERNOR_AVAILABLE = True
    print("✅ Expiry Governor imported")
except ImportError:
    EXPIRY_GOVERNOR_AVAILABLE = False
    print("⚠️ Expiry Governor not available")
    class ExpiryGovernor:
        def evaluate(self, context):
            return {"allowed": True, "decision": "ALLOW"}

# 🔥 IMPORT Expiry Selector - NEW
try:
    from src.ai.options.expiry_selector import ExpirySelector
    EXPIRY_SELECTOR_AVAILABLE = True
    print("✅ ExpirySelector imported")
except ImportError:
    EXPIRY_SELECTOR_AVAILABLE = False
    print("⚠️ ExpirySelector not available")
    class ExpirySelector:
        def select_expiry(self, chain_data):
            return chain_data.get("expiry") if chain_data else None

# 🔥🔥🔥🔥🔥🔥🔥🔥 IMPORT EXPIRY INTELLIGENCE - PRO-DESK AI
try:
    from src.ai.intelligence.options.expiry_intelligence import ExpiryIntelligence
    EXPIRY_INTELLIGENCE_AVAILABLE = True
    print("✅✅✅✅✅✅✅✅ ExpiryIntelligence imported (PRO-DESK AI)")
except ImportError as e:
    print(f"⚠️ ExpiryIntelligence not available: {e}")
    EXPIRY_INTELLIGENCE_AVAILABLE = False
    ExpiryIntelligence = None

# 🔥🔥🔥🔥🔥🔥🔥🔥🔥 IMPORT MARKET EDGE INTELLIGENCE
try:
    from src.ai.intelligence.options.market_edge_intelligence import MarketEdgeIntelligence
    MARKET_EDGE_AVAILABLE = True
    print("✅✅✅✅✅✅✅✅✅ MarketEdgeIntelligence imported (MARKET EDGE)")
except ImportError as e:
    print(f"⚠️ MarketEdgeIntelligence not available: {e}")
    MARKET_EDGE_AVAILABLE = False
    MarketEdgeIntelligence = None

# Import Money Memory
try:
    from src.ai.intelligence.money_memory.self_improvement_controller import SelfImprovementController
    MONEY_MEMORY_AVAILABLE = True
    print("✅ Money Memory Self Improvement Controller imported")
except ImportError as e:
    print(f"⚠️ Money Memory not available: {e}")
    MONEY_MEMORY_AVAILABLE = False
    SelfImprovementController = None

# 🔥 IMPORT Opportunity Heatmap - CRITICAL FOR PATTERN LEARNING
try:
    from src.ai.intelligence.runtime.opportunity_heatmap import OpportunityHeatmap
    HEATMAP_AVAILABLE = True
    HEATMAP = OpportunityHeatmap(window=120)
    print("✅✅✅ OpportunityHeatmap initialized (120min window)")
except ImportError:
    try:
        from ai.intelligence.runtime.opportunity_heatmap import OpportunityHeatmap
        HEATMAP_AVAILABLE = True
        HEATMAP = OpportunityHeatmap(window=120)
        print("✅✅✅ OpportunityHeatmap initialized (fallback, 120min window)")
    except ImportError:
        HEATMAP_AVAILABLE = False
        HEATMAP = None
        print("⚠️ OpportunityHeatmap not available")

# Kotak Neo connector
try:
    from src.ai.execution.kotak_neo_adapter import KotakNeoTerminal
    KOTAK_AVAILABLE = True
except ImportError:
    KOTAK_AVAILABLE = False

# NSE Fetcher
try:
    from src.data_sources.nse_fetcher import NSEFetcher
    NSE_FETCHER_AVAILABLE = True
    nse_fetcher = NSEFetcher()
    print("✅ NSE Fetcher available")
except ImportError:
    print("⚠️ NSE Fetcher not available")
    NSE_FETCHER_AVAILABLE = False
    nse_fetcher = None


# ============================================================================
# 🔥🔥🔥 ULTRA FAST STRIKE WINDOW GENERATOR - FOR ALL SYMBOLS
# ============================================================================

class StrikeWindowGenerator:
    def __init__(self):
        # Strike intervals for all symbols
        self.strike_intervals = {
            # Index Options
            "NIFTY": 50,
            "BANKNIFTY": 100,
            "FINNIFTY": 50,
            "SENSEX": 100,
            "MIDCPNIFTY": 25,
            # Commodities
            "GOLD": 100,
            "GOLDMINI": 50,
            "SILVER": 1000,
            "SILVERMICRO": 500,
            "CRUDEOIL": 10,
            "COPPER": 5,
            "NATURALGAS": 5,
            "ZINC": 2,
            "LEAD": 2,
            "ALUMINIUM": 2,
            "NICKEL": 10,
            "COTTON": 100,
            "GUARSEED": 50,
            "CHANA": 50,
            "DEFAULT": 50
        }
        
        # Window sizes for all symbols (11 strikes total: ATM ±5)
        self.window_sizes = {
            # Index Options - 5 each side = 11 total
            "NIFTY": 5,
            "BANKNIFTY": 5,
            "FINNIFTY": 5,
            "SENSEX": 5,
            "MIDCPNIFTY": 5,
            # Commodities - 5 each side = 11 total
            "GOLD": 5,
            "GOLDMINI": 5,
            "SILVER": 5,
            "SILVERMICRO": 5,
            "CRUDEOIL": 5,
            "COPPER": 5,
            "NATURALGAS": 5,
            "ZINC": 5,
            "LEAD": 5,
            "ALUMINIUM": 5,
            "NICKEL": 5,
            "COTTON": 5,
            "GUARSEED": 5,
            "CHANA": 5,
            "DEFAULT": 5
        }
        
        # Index symbols list
        self.index_symbols = ["NIFTY", "BANKNIFTY", "FINNIFTY", "SENSEX", "MIDCPNIFTY"]
        
        print("   ⚡ StrikeWindowGenerator initialized for ALL SYMBOLS")
        print(f"   📊 Index symbols: {len(self.index_symbols)}")
        print(f"   📊 Window size: 5 (11 strikes total: ATM ±5)")
    
    def get_strike_interval(self, symbol: str) -> int:
        return self.strike_intervals.get(symbol, self.strike_intervals["DEFAULT"])
    
    def get_window_size(self, symbol: str) -> int:
        return self.window_sizes.get(symbol, self.window_sizes["DEFAULT"])
    
    def is_index_symbol(self, symbol: str) -> bool:
        return symbol in self.index_symbols
    
    def generate_strikes(self, symbol: str, spot: float) -> List[float]:
        """Generate strikes for any symbol"""
        interval = self.get_strike_interval(symbol)
        window = self.get_window_size(symbol)
        
        # Calculate ATM strike
        atm = round(spot / interval) * interval
        
        # Generate strikes
        strikes = []
        for i in range(-window, window + 1):
            strike = atm + (i * interval)
            if strike > 0:
                strikes.append(strike)
        
        print(f"   ⚡ Strike window: {len(strikes)} strikes around {atm} (ATM ±{window}) for {symbol}")
        return strikes
    
    def generate_for_index(self, symbol: str, spot: float) -> List[float]:
        """Generate strikes for index symbols (NIFTY, BANKNIFTY, FINNIFTY, etc.)"""
        interval = self.strike_intervals.get(symbol, 50)
        window = self.window_sizes.get(symbol, 5)
        
        atm = round(spot / interval) * interval
        strikes = []
        for i in range(-window, window + 1):
            strike = atm + (i * interval)
            if strike > 0:
                strikes.append(strike)
        
        print(f"   ⚡ {symbol} index window: {len(strikes)} strikes (ATM ±{window})")
        return strikes
    
    def generate_for_commodity(self, symbol: str, spot: float) -> List[float]:
        """Generate strikes for commodity symbols"""
        if symbol == "GOLD":
            interval, window = 100, 5
        elif symbol == "SILVER":
            interval, window = 1000, 5
        elif symbol == "CRUDEOIL":
            interval, window = 10, 5
        elif symbol == "NATURALGAS":
            interval, window = 5, 5
        elif symbol == "COPPER":
            interval, window = 5, 5
        else:
            interval = self.get_strike_interval(symbol)
            window = self.get_window_size(symbol)
        
        atm = round(spot / interval) * interval
        strikes = []
        for i in range(-window, window + 1):
            strike = atm + (i * interval)
            if strike > 0:
                strikes.append(strike)
        
        print(f"   ⚡ {symbol} commodity window: {len(strikes)} strikes (ATM ±{window})")
        return strikes


# ============================================================================
# 🔥🔥🔥 15-SECOND CACHE - INCREASED FROM 3s TO PREVENT RATE LIMITS
# ============================================================================

class ChainCache:
    def __init__(self, ttl_seconds: int = 15):  # 🔥 FIX: 15 seconds TTL
        self.cache = {}
        self.ttl = ttl_seconds
        self.hits = 0
        self.misses = 0
        print(f"   ⚡ ChainCache initialized with {ttl_seconds}s TTL (RATE LIMIT SAFE)")
    
    def get(self, symbol: str, strikes_tuple: tuple) -> Optional[List[Dict]]:
        key = f"{symbol}_{hash(strikes_tuple)}"
        if key in self.cache:
            data, timestamp = self.cache[key]
            age = time_module.time() - timestamp
            if age < self.ttl:
                self.hits += 1
                print(f"   ⚡ Cache HIT ({age:.1f}s old)")
                return data
            else:
                del self.cache[key]
        self.misses += 1
        return None
    
    def set(self, symbol: str, strikes_tuple: tuple, data: List[Dict]):
        key = f"{symbol}_{hash(strikes_tuple)}"
        self.cache[key] = (data, time_module.time())
    
    def clear(self):
        self.cache.clear()
        self.hits = 0
        self.misses = 0
    
    def get_stats(self) -> Dict:
        total = self.hits + self.misses
        hit_rate = (self.hits / total * 100) if total > 0 else 0
        return {
            "hits": self.hits,
            "misses": self.misses,
            "total": total,
            "hit_rate": round(hit_rate, 1),
            "cache_size": len(self.cache)
        }


# ============================================================================
# 🔥🔥🔥 ULTRA FAST CHAIN FETCHER - NO DIRECT API CALLS
# ============================================================================

class UltraFastChainFetcher:
    def __init__(self, adapter):
        self.adapter = adapter
        self.cache = ChainCache(ttl_seconds=15)  # 🔥 FIX: 15-second cache
        self.window_generator = StrikeWindowGenerator()
        self.last_fetch = {}
        self.total_fetch_time = 0
        self.fetch_count = 0
        self.error_count = 0
        print(f"   ⚡ UltraFastChainFetcher initialized with 15s cache (RATE LIMIT SAFE)")
    
    def fetch_chain(self, symbol: str, spot: float, force_refresh: bool = False) -> Dict[str, Any]:
        """Fetch option chain using window generator - NO DIRECT API CALLS"""
        start_time = time_module.time()
        
        # Determine if index or commodity
        if symbol in ["GOLD", "SILVER", "CRUDEOIL", "NATURALGAS", "COPPER", "ZINC", "LEAD", "ALUMINIUM", "NICKEL"]:
            strikes = self.window_generator.generate_for_commodity(symbol, spot)
        else:
            strikes = self.window_generator.generate_for_index(symbol, spot)
        
        strikes_tuple = tuple(strikes)
        
        # Check cache first
        if not force_refresh:
            cached = self.cache.get(symbol, strikes_tuple)
            if cached:
                fetch_time = time_module.time() - start_time
                return {
                    "chain": cached,
                    "strikes": strikes,
                    "atm": self._calculate_atm(symbol, spot),
                    "cache_hit": True,
                    "fetch_time_ms": round(fetch_time * 1000, 1),
                    "strike_count": len(cached),
                    "symbol": symbol
                }
        
        # Fetch from API (controlled calls)
        print(f"   ⚡ Fetching {len(strikes)} strikes for {symbol} (WINDOW={len(strikes)})...")
        chain = []
        expiry = self._get_expiry(symbol)
        
        fetch_errors = 0
        
        # 🔥 CRITICAL: Use bulk quotes if adapter supports it
        if hasattr(self.adapter, 'get_bulk_quotes'):
            # Collect all tokens first
            all_tokens = []
            token_to_strike = {}
            
            for strike in strikes:
                ce_token = self._get_token(symbol, strike, "CE", expiry)
                pe_token = self._get_token(symbol, strike, "PE", expiry)
                
                if ce_token:
                    all_tokens.append(str(ce_token))
                    token_to_strike[str(ce_token)] = (strike, "CE")
                if pe_token:
                    all_tokens.append(str(pe_token))
                    token_to_strike[str(pe_token)] = (strike, "PE")
            
            if all_tokens:
                # 🔥 1 API CALL for ALL tokens!
                bulk_quotes = self.adapter.get_bulk_quotes(all_tokens, 'nse_fo')
                
                # Build chain from bulk quotes
                for strike in strikes:
                    ce_token = self._get_token(symbol, strike, "CE", expiry)
                    pe_token = self._get_token(symbol, strike, "PE", expiry)
                    
                    ce_quote = bulk_quotes.get(str(ce_token), {}) if ce_token else {}
                    pe_quote = bulk_quotes.get(str(pe_token), {}) if pe_token else {}
                    
                    chain.append({
                        "strike": strike,
                        "expiry": expiry,
                        "ce_ltp": ce_quote.get("ltp", 0),
                        "ce_bid": ce_quote.get("bid", 0),
                        "ce_ask": ce_quote.get("ask", 0),
                        "ce_vol": ce_quote.get("volume", 1) or 1,
                        "ce_oi": ce_quote.get("oi", 0),
                        "ce_change": ce_quote.get("change", 0),
                        "pe_ltp": pe_quote.get("ltp", 0),
                        "pe_bid": pe_quote.get("bid", 0),
                        "pe_ask": pe_quote.get("ask", 0),
                        "pe_vol": pe_quote.get("volume", 1) or 1,
                        "pe_oi": pe_quote.get("oi", 0),
                        "pe_change": pe_quote.get("change", 0)
                    })
                
                print(f"   ⚡ BULK QUOTE: {len(all_tokens)} options in 1 API call")
            else:
                fetch_errors = len(strikes) * 2
        
        else:
            # Fallback to individual calls (slow)
            for strike in strikes:
                try:
                    call_data = self._fetch_option(symbol, strike, "CE", expiry)
                    put_data = self._fetch_option(symbol, strike, "PE", expiry)
                    
                    if call_data is None:
                        call_data = {"ltp": 0, "bid": 0, "ask": 0, "volume": 0, "oi": 0, "change": 0}
                        fetch_errors += 1
                    if put_data is None:
                        put_data = {"ltp": 0, "bid": 0, "ask": 0, "volume": 0, "oi": 0, "change": 0}
                        fetch_errors += 1
                    
                    call_volume = call_data.get("volume", 0) or 1
                    put_volume = put_data.get("volume", 0) or 1
                    
                    chain.append({
                        "strike": strike,
                        "expiry": expiry,
                        "ce_ltp": call_data.get("ltp", 0),
                        "ce_bid": call_data.get("bid", 0),
                        "ce_ask": call_data.get("ask", 0),
                        "ce_vol": call_volume,
                        "ce_oi": call_data.get("oi", 0),
                        "ce_change": call_data.get("change", 0),
                        "pe_ltp": put_data.get("ltp", 0),
                        "pe_bid": put_data.get("bid", 0),
                        "pe_ask": put_data.get("ask", 0),
                        "pe_vol": put_volume,
                        "pe_oi": put_data.get("oi", 0),
                        "pe_change": put_data.get("change", 0)
                    })
                except Exception as e:
                    print(f"      ⚠️ Error fetching {symbol} {strike}: {e}")
                    fetch_errors += 1
                    chain.append({
                        "strike": strike,
                        "expiry": expiry,
                        "ce_ltp": 0, "ce_bid": 0, "ce_ask": 0, "ce_vol": 1, "ce_oi": 0, "ce_change": 0,
                        "pe_ltp": 0, "pe_bid": 0, "pe_ask": 0, "pe_vol": 1, "pe_oi": 0, "pe_change": 0
                    })
        
        # Store in cache
        self.cache.set(symbol, strikes_tuple, chain)
        fetch_time = time_module.time() - start_time
        self.total_fetch_time += fetch_time
        self.fetch_count += 1
        self.error_count += fetch_errors
        
        print(f"   ⚡ Fetch complete: {fetch_time*1000:.1f}ms for {len(strikes)} strikes (errors: {fetch_errors})")
        
        return {
            "chain": chain,
            "strikes": strikes,
            "atm": self._calculate_atm(symbol, spot),
            "cache_hit": False,
            "fetch_time_ms": round(fetch_time * 1000, 1),
            "strike_count": len(chain),
            "symbol": symbol,
            "expiry": expiry,
            "errors": fetch_errors
        }
    
    def _get_token(self, symbol: str, strike: float, opt_type: str, expiry: str) -> Optional[str]:
        """Get token for option - uses adapter's token maps"""
        if not hasattr(self.adapter, 'nse_options'):
            return None
        
        options = self.adapter.nse_options.get(symbol, [])
        for opt in options:
            if (abs(opt['strike'] - strike) < 0.1 and 
                opt['type'] == opt_type and 
                opt['expiry'] == expiry):
                return opt['token']
        return None
    
    def _calculate_atm(self, symbol: str, spot: float) -> float:
        """Calculate ATM strike based on symbol"""
        interval = self.window_generator.get_strike_interval(symbol)
        return round(spot / interval) * interval
    
    def _get_expiry(self, symbol: str) -> str:
        """Get expiry date based on symbol"""
        from datetime import datetime, timedelta
        today = datetime.now()
        
        # Index options expiry (Thursday)
        if symbol in ["NIFTY", "BANKNIFTY", "FINNIFTY", "MIDCPNIFTY"]:
            days_to_thursday = (3 - today.weekday()) % 7
            if days_to_thursday == 0:
                days_to_thursday = 7
            expiry = today + timedelta(days=days_to_thursday)
            return expiry.strftime("%Y-%m-%d")
        
        # Commodity expiry (usually 5th of month)
        else:
            if today.day > 25:
                if today.month == 12:
                    expiry = today.replace(year=today.year+1, month=1, day=5)
                else:
                    expiry = today.replace(month=today.month+1, day=5)
            else:
                expiry = today.replace(day=5)
            return expiry.strftime("%Y-%m-%d")
    
    def _fetch_option(self, symbol: str, strike: float, opt_type: str, expiry: str) -> Dict:
        """Fetch option data - SINGLE API CALL per option (fallback)"""
        if not self.adapter or not hasattr(self.adapter, 'get_quote'):
            return {"ltp": 0, "bid": 0, "ask": 0, "volume": 0, "oi": 0, "change": 0}
        
        try:
            # Get token from nse_options
            options = self.adapter.nse_options.get(symbol, [])
            token = None
            for opt in options:
                if (abs(opt['strike'] - strike) < 0.1 and 
                    opt['type'] == opt_type and 
                    opt['expiry'] == expiry):
                    token = opt['token']
                    break
            
            if not token:
                return {"ltp": 0, "bid": 0, "ask": 0, "volume": 0, "oi": 0, "change": 0}
            
            quote = self.adapter.get_quote('nse_fo', str(token))
            
            if not quote:
                return {"ltp": 0, "bid": 0, "ask": 0, "volume": 0, "oi": 0, "change": 0}
            
            return {
                "ltp": quote.get("ltp", 0),
                "bid": quote.get("bid", 0),
                "ask": quote.get("ask", 0),
                "volume": quote.get("volume", 0),
                "oi": quote.get("oi", 0),
                "change": quote.get("change", 0)
            }
        except Exception as e:
            print(f"      ⚠️ Error fetching {symbol} {strike}{opt_type}: {e}")
            return {"ltp": 0, "bid": 0, "ask": 0, "volume": 0, "oi": 0, "change": 0}
    
    def get_stats(self) -> Dict:
        """Get fetcher statistics"""
        avg_time = (self.total_fetch_time / self.fetch_count * 1000) if self.fetch_count > 0 else 0
        error_rate = (self.error_count / (self.fetch_count * 22) * 100) if self.fetch_count > 0 else 0
        return {
            "total_fetches": self.fetch_count,
            "avg_fetch_time_ms": round(avg_time, 1),
            "total_errors": self.error_count,
            "error_rate": round(error_rate, 1),
            "cache_stats": self.cache.get_stats()
        }
    
    def clear_cache(self):
        """Clear the cache"""
        self.cache.clear()
        print("   ⚡ Cache cleared")


# Price History for commodities
class PriceHistory:
    def __init__(self, max_length: int = 20):
        self.prices = []
        self.volumes = []
        self.max_length = max_length
        self.last_atr = 0
    
    def add(self, high: float, low: float, close: float, volume: int):
        self.prices.append({"high": high, "low": low, "close": close, "timestamp": datetime.now()})
        self.volumes.append(volume)
        
        if len(self.prices) > self.max_length:
            self.prices.pop(0)
            self.volumes.pop(0)
        
        if len(self.prices) > 1:
            tr_sum = 0
            for i in range(1, len(self.prices)):
                prev_close = self.prices[i-1]["close"]
                curr_high = self.prices[i]["high"]
                curr_low = self.prices[i]["low"]
                tr = max(curr_high - curr_low, abs(curr_high - prev_close), abs(curr_low - prev_close))
                tr_sum += tr
            self.last_atr = tr_sum / (len(self.prices) - 1)
    
    def get_atr(self) -> float:
        return self.last_atr
    
    def get_avg_volume(self) -> float:
        if not self.volumes:
            return 50000
        return sum(self.volumes) / len(self.volumes)


COMMODITY_HISTORY = {}


# ============================================================================
# 🔥🔥🔥 MAIN SCAN ENGINE - WITH CENTRAL DECISION BRAIN & CORE WIRING FIX
# ============================================================================

class ScanEngine:
    _expiry_governor_instance = None
    _options_brain_instance = None
    _strategy_engine_instance = None
    _fusion_engine_instance = None
    _intelligence_orchestrator_instance = None
    _lstm_engine_instance = None
    _quantum_engine_instance = None
    _market_memory_instance = None
    _depth_analyzer_instance = None
    _chain_observer_instance = None
    _gamma_engine_instance = None
    _liquidity_engine_instance = None
    _gravity_engine_instance = None
    _instrument_resolver_instance = None
    _expiry_ai_instance = None
    _edge_engine_instance = None
    _validator_instance = None
    _expiry_filter_instance = None
    _central_brain_instance = None
    _risk_engine_instance = None  # 🔥 NEW: Risk engine singleton
    
    _market_intent_engine_instance = None
    _volume_detector_instance = None
    _false_breakout_detector_instance = None
    _micro_timing_engine_instance = None
    _expiry_playbook_engine_instance = None
    _strike_migration_tracker_instance = None

    def __init__(self, context):
        self.config = context.copy()
        self.last_edge_strength = 0
        self.cooldown_until = 0
        self.scan_count = 0
        self.danger_threshold = 0.4
        self.nse_fetcher = nse_fetcher if NSE_FETCHER_AVAILABLE else None
        self.current_regime = context.get("regime", "TRENDING_BULL")
        self.live_adapter = None
        self.self_improver = None
        self.chain_fetcher = None  # Will be initialized when adapter is set
        
        # 🔥🔥🔥 CENTRAL DECISION BRAIN (MASTER INTELLIGENCE)
        if CENTRAL_BRAIN_AVAILABLE and CentralDecisionBrain:
            if ScanEngine._central_brain_instance is None:
                try:
                    self.central_brain = CentralDecisionBrain()
                    ScanEngine._central_brain_instance = self.central_brain
                    print("✅✅✅✅✅✅✅ CentralDecisionBrain initialized (MASTER INTELLIGENCE)")
                except Exception as e:
                    print(f"⚠️ CentralDecisionBrain init failed: {e}")
                    self.central_brain = None
            else:
                self.central_brain = ScanEngine._central_brain_instance
                print("   Using existing CentralDecisionBrain (MASTER INTELLIGENCE)")
        else:
            self.central_brain = None
            print("⚠️ CentralDecisionBrain not available - using fallback")
        
        # 🔥🔥🔥 EXPIRY STRATEGY FILTER - PSYCHOLOGY FIREWALL (LAYER 0)
        if EXPIRY_FILTER_AVAILABLE and ExpiryStrategyEligibilityFilter:
            if ScanEngine._expiry_filter_instance is None:
                try:
                    self.expiry_filter = ExpiryStrategyEligibilityFilter()
                    ScanEngine._expiry_filter_instance = self.expiry_filter
                    print("✅✅✅✅✅ ExpiryStrategyFilter initialized (LAYER 0 - PSYCHOLOGY FIREWALL)")
                except Exception as e:
                    print(f"⚠️ ExpiryStrategyFilter init failed: {e}")
                    self.expiry_filter = None
            else:
                self.expiry_filter = ScanEngine._expiry_filter_instance
                print("   Using existing ExpiryStrategyFilter (PSYCHOLOGY FIREWALL)")
        else:
            self.expiry_filter = None
            print("⚠️ ExpiryStrategyFilter not available - psychology firewall disabled")
        
        # Chain Observer
        if CHAIN_OBSERVER_AVAILABLE and OptionChainObserver:
            if ScanEngine._chain_observer_instance is None:
                try:
                    self.chain_observer = OptionChainObserver()
                    ScanEngine._chain_observer_instance = self.chain_observer
                    print("✅✅✅ OptionChainObserver initialized (PATTERN DETECTOR)")
                except Exception as e:
                    print(f"⚠️ ChainObserver init failed: {e}")
                    self.chain_observer = None
            else:
                self.chain_observer = ScanEngine._chain_observer_instance
                print("   Using existing OptionChainObserver (PATTERN DETECTOR)")
        else:
            self.chain_observer = None
        
        # Expiry Governor
        if EXPIRY_GOVERNOR_AVAILABLE:
            if ScanEngine._expiry_governor_instance is None:
                self.expiry_governor = ExpiryGovernor()
                ScanEngine._expiry_governor_instance = self.expiry_governor
                print("✅ Expiry Governor initialized")
            else:
                self.expiry_governor = ScanEngine._expiry_governor_instance
                print("   Using existing Expiry Governor")
        else:
            self.expiry_governor = None
        
        # Gamma Engine
        if GAMMA_ENGINE_AVAILABLE and gamma_engine:
            if ScanEngine._gamma_engine_instance is None:
                self.gamma_engine = gamma_engine
                ScanEngine._gamma_engine_instance = gamma_engine
                print("✅✅✅ Gamma Exposure Engine initialized (INDEX OPTIONS ONLY)")
            else:
                self.gamma_engine = ScanEngine._gamma_engine_instance
                print("   Using existing Gamma Exposure Engine")
        else:
            self.gamma_engine = None
        
        # Liquidity Engine
        if LIQUIDITY_ENGINE_AVAILABLE and InstitutionalLiquidityEngine:
            if ScanEngine._liquidity_engine_instance is None:
                try:
                    self.liquidity_engine = InstitutionalLiquidityEngine()
                    ScanEngine._liquidity_engine_instance = self.liquidity_engine
                    print("✅✅✅✅ InstitutionalLiquidityEngine initialized (SMART MONEY TRACKER)")
                except Exception as e:
                    print(f"⚠️ LiquidityEngine init failed: {e}")
                    self.liquidity_engine = None
            else:
                self.liquidity_engine = ScanEngine._liquidity_engine_instance
                print("   Using existing InstitutionalLiquidityEngine")
        else:
            self.liquidity_engine = None
        
        # Gravity Engine
        if GRAVITY_ENGINE_AVAILABLE and StrikeGravityEngine:
            if ScanEngine._gravity_engine_instance is None:
                try:
                    self.gravity_engine = StrikeGravityEngine()
                    ScanEngine._gravity_engine_instance = self.gravity_engine
                    print("✅✅✅✅✅ StrikeGravityEngine initialized (STRIKE ATTRACTION)")
                except Exception as e:
                    print(f"⚠️ GravityEngine init failed: {e}")
                    self.gravity_engine = None
            else:
                self.gravity_engine = ScanEngine._gravity_engine_instance
                print("   Using existing StrikeGravityEngine")
        else:
            self.gravity_engine = None
        
        # Instrument Master Resolver
        if INSTRUMENT_RESOLVER_AVAILABLE and InstrumentMasterResolver:
            if ScanEngine._instrument_resolver_instance is None:
                try:
                    self.instrument_resolver = InstrumentMasterResolver(
                        "src/ai/execution/data/instruments"
                    )
                    ScanEngine._instrument_resolver_instance = self.instrument_resolver
                    print("✅✅✅✅✅✅ InstrumentMasterResolver initialized (MASTER INSTRUMENT DATA)")
                except Exception as e:
                    print(f"⚠️ InstrumentResolver init failed: {e}")
                    self.instrument_resolver = None
            else:
                self.instrument_resolver = ScanEngine._instrument_resolver_instance
                print("   Using existing InstrumentMasterResolver")
        else:
            self.instrument_resolver = None
        
        # Expiry Intelligence
        if EXPIRY_INTELLIGENCE_AVAILABLE and ExpiryIntelligence:
            if ScanEngine._expiry_ai_instance is None:
                try:
                    self.expiry_ai = ExpiryIntelligence()
                    ScanEngine._expiry_ai_instance = self.expiry_ai
                    print("✅✅✅✅✅✅✅✅ ExpiryIntelligence initialized (LAYER 1 - PRO-DESK AI)")
                except Exception as e:
                    print(f"⚠️ ExpiryIntelligence init failed: {e}")
                    self.expiry_ai = None
            else:
                self.expiry_ai = ScanEngine._expiry_ai_instance
                print("   Using existing ExpiryIntelligence (LAYER 1 - PRO-DESK AI)")
        else:
            self.expiry_ai = None
            print("⚠️ ExpiryIntelligence not available - using basic expiry")
        
        # Market Edge Intelligence
        if MARKET_EDGE_AVAILABLE and MarketEdgeIntelligence:
            if ScanEngine._edge_engine_instance is None:
                try:
                    self.edge_engine = MarketEdgeIntelligence()
                    ScanEngine._edge_engine_instance = self.edge_engine
                    print("✅✅✅✅✅✅✅✅✅ MarketEdgeIntelligence initialized (LAYER 2 - MARKET EDGE)")
                except Exception as e:
                    print(f"⚠️ MarketEdgeIntelligence init failed: {e}")
                    self.edge_engine = None
            else:
                self.edge_engine = ScanEngine._edge_engine_instance
                print("   Using existing MarketEdgeIntelligence (LAYER 2)")
        else:
            self.edge_engine = None
            print("⚠️ MarketEdgeIntelligence not available - using basic edge")
        
        # Option Price Validator
        if PRICE_VALIDATOR_AVAILABLE and OptionPriceValidator:
            if ScanEngine._validator_instance is None:
                try:
                    self.validator = OptionPriceValidator()
                    ScanEngine._validator_instance = self.validator
                    print("✅✅✅✅✅✅✅ OptionPriceValidator initialized (LAYER 3 - PRICE VALIDATION)")
                except Exception as e:
                    print(f"⚠️ OptionPriceValidator init failed: {e}")
                    self.validator = None
            else:
                self.validator = ScanEngine._validator_instance
                print("   Using existing OptionPriceValidator (LAYER 3)")
        else:
            self.validator = None
            print("⚠️ OptionPriceValidator not available - skipping validation")
        
        # 🔥🔥🔥 BOSS RISK ENGINE (FINAL RISK LAYER)
        if RISK_ENGINE_AVAILABLE and BossRiskEngine:
            if ScanEngine._risk_engine_instance is None:
                try:
                    self.risk_engine = BossRiskEngine()
                    ScanEngine._risk_engine_instance = self.risk_engine
                    print("✅✅✅✅✅✅✅✅✅✅ BossRiskEngine initialized (FINAL RISK LAYER)")
                except Exception as e:
                    print(f"⚠️ RiskEngine init failed: {e}")
                    self.risk_engine = None
            else:
                self.risk_engine = ScanEngine._risk_engine_instance
                print("   Using existing BossRiskEngine (FINAL RISK LAYER)")
        else:
            self.risk_engine = None
            print("⚠️ BossRiskEngine not available - risk layer disabled")
        
        # Options Money Brain
        try:
            from src.ai.intelligence.options.options_money_brain import options_money_brain
            self.options_brain = options_money_brain
            print("✅ OptionsMoneyBrain singleton imported (CORE EDGE)")
        except ImportError as e:
            print(f"⚠️ OptionsMoneyBrain not available: {e}")
            self.options_brain = None
        self.options_money_brain = self.options_brain
        
        # Strategy Brain
        if STRATEGY_BRAIN_AVAILABLE and MasterStrategyOrchestrator:
            if ScanEngine._strategy_engine_instance is None:
                self.strategy_engine = MasterStrategyOrchestrator()
                ScanEngine._strategy_engine_instance = self.strategy_engine
                print("✅ MasterStrategyOrchestrator initialized")
            else:
                self.strategy_engine = ScanEngine._strategy_engine_instance
                print("   Using existing MasterStrategyOrchestrator")
        else:
            self.strategy_engine = None
        
        # Options Intelligence Engines
        if OPTIONS_INTELLIGENCE_AVAILABLE:
            if ScanEngine._market_intent_engine_instance is None and MarketIntentEngine:
                self.market_intent_engine = MarketIntentEngine()
                ScanEngine._market_intent_engine_instance = self.market_intent_engine
                print("✅ MarketIntentEngine initialized")
            else:
                self.market_intent_engine = ScanEngine._market_intent_engine_instance
                print("   Using existing MarketIntentEngine")
            
            if ScanEngine._volume_detector_instance is None and VolumeBuildUpDetector:
                self.volume_detector = VolumeBuildUpDetector()
                ScanEngine._volume_detector_instance = self.volume_detector
                print("✅ VolumeBuildUpDetector initialized")
            else:
                self.volume_detector = ScanEngine._volume_detector_instance
                print("   Using existing VolumeBuildUpDetector")
            
            if ScanEngine._false_breakout_detector_instance is None and FalseBreakoutDetector:
                self.false_breakout_detector = FalseBreakoutDetector()
                ScanEngine._false_breakout_detector_instance = self.false_breakout_detector
                print("✅ FalseBreakoutDetector initialized")
            else:
                self.false_breakout_detector = ScanEngine._false_breakout_detector_instance
                print("   Using existing FalseBreakoutDetector")
            
            if ScanEngine._micro_timing_engine_instance is None and IntradayMicroTimingEngine:
                self.micro_timing_engine = IntradayMicroTimingEngine()
                ScanEngine._micro_timing_engine_instance = self.micro_timing_engine
                print("✅ IntradayMicroTimingEngine initialized")
            else:
                self.micro_timing_engine = ScanEngine._micro_timing_engine_instance
                print("   Using existing IntradayMicroTimingEngine")
            
            if ScanEngine._expiry_playbook_engine_instance is None and ExpiryDayPlaybookEngine:
                self.expiry_playbook_engine = ExpiryDayPlaybookEngine()
                ScanEngine._expiry_playbook_engine_instance = self.expiry_playbook_engine
                print("✅ ExpiryDayPlaybookEngine initialized")
            else:
                self.expiry_playbook_engine = ScanEngine._expiry_playbook_engine_instance
                print("   Using existing ExpiryDayPlaybookEngine")
            
            if ScanEngine._strike_migration_tracker_instance is None and StrikeMigrationTracker:
                self.strike_migration_tracker = StrikeMigrationTracker()
                ScanEngine._strike_migration_tracker_instance = self.strike_migration_tracker
                print("✅ StrikeMigrationTracker initialized")
            else:
                self.strike_migration_tracker = ScanEngine._strike_migration_tracker_instance
                print("   Using existing StrikeMigrationTracker")
        else:
            self.market_intent_engine = None
            self.volume_detector = None
            self.false_breakout_detector = None
            self.micro_timing_engine = None
            self.expiry_playbook_engine = None
            self.strike_migration_tracker = None
        
        # Fusion Engine
        if FUSION_ENGINE_AVAILABLE and EnhancedTradingEngine:
            if ScanEngine._fusion_engine_instance is None:
                self.fusion_engine = EnhancedTradingEngine()
                ScanEngine._fusion_engine_instance = self.fusion_engine
                print("✅ EnhancedTradingEngine initialized")
            else:
                self.fusion_engine = ScanEngine._fusion_engine_instance
                print("   Using existing EnhancedTradingEngine")
        else:
            self.fusion_engine = None
        
        # Trade Intelligence Orchestrator
        if TRADE_INTELLIGENCE_AVAILABLE and TradeIntelligenceOrchestrator:
            if ScanEngine._intelligence_orchestrator_instance is None:
                try:
                    self.intelligence_orchestrator = TradeIntelligenceOrchestrator()
                    ScanEngine._intelligence_orchestrator_instance = self.intelligence_orchestrator
                    print("✅ TradeIntelligenceOrchestrator initialized")
                except Exception as e:
                    print(f"⚠️ TradeIntelligenceOrchestrator init failed: {e}")
                    self.intelligence_orchestrator = None
            else:
                self.intelligence_orchestrator = ScanEngine._intelligence_orchestrator_instance
                print("   Using existing TradeIntelligenceOrchestrator")
        else:
            self.intelligence_orchestrator = None
        
        # LSTM Engine
        if LSTM_AVAILABLE and LSTMInferenceEngine:
            if ScanEngine._lstm_engine_instance is None:
                try:
                    base_model = BaseLSTM(input_size=10, hidden_size=128, num_layers=3)
                    
                    if REGIME_DETECTOR_AVAILABLE and RegimeDetector:
                        regime_detector = RegimeDetector()
                    else:
                        class SimpleRegimeDetector:
                            def detect_regime(self, data):
                                return {"regime": "NEUTRAL", "confidence": 0.5}
                        regime_detector = SimpleRegimeDetector()
                    
                    adaptive_model = AdaptiveLSTM(base_lstm=base_model, regime_detector=regime_detector)
                    self.lstm_engine = LSTMInferenceEngine(model=adaptive_model, batch_size=32, sequence_length=60)
                    ScanEngine._lstm_engine_instance = self.lstm_engine
                    print("✅ LSTMInferenceEngine initialized")
                except Exception as e:
                    print(f"⚠️ LSTM init failed: {e}")
                    self.lstm_engine = None
            else:
                self.lstm_engine = ScanEngine._lstm_engine_instance
                print("   Using existing LSTMInferenceEngine")
        else:
            self.lstm_engine = None
        
        # Quantum Engine
        if QUANTUM_AVAILABLE and QuantumMarketSentiment:
            if ScanEngine._quantum_engine_instance is None:
                try:
                    self.quantum_engine = QuantumMarketSentiment()
                    ScanEngine._quantum_engine_instance = self.quantum_engine
                    print("✅ QuantumMarketSentiment initialized")
                except Exception as e:
                    print(f"⚠️ Quantum init failed: {e}")
                    self.quantum_engine = None
            else:
                self.quantum_engine = ScanEngine._quantum_engine_instance
                print("   Using existing QuantumMarketSentiment")
        else:
            self.quantum_engine = None
        
        # Market Memory
        if MARKET_MEMORY_AVAILABLE and MarketMemory:
            if ScanEngine._market_memory_instance is None:
                try:
                    self.market_memory = MarketMemory()
                    ScanEngine._market_memory_instance = self.market_memory
                    print("✅ MarketMemory initialized")
                except Exception as e:
                    print(f"⚠️ MarketMemory init failed: {e}")
                    self.market_memory = None
            else:
                self.market_memory = ScanEngine._market_memory_instance
                print("   Using existing MarketMemory")
        else:
            self.market_memory = None
        
        # Depth Analyzer
        if DEPTH_ANALYZER_AVAILABLE and OrderBookDepthAnalyzer:
            if ScanEngine._depth_analyzer_instance is None:
                try:
                    self.depth_analyzer = OrderBookDepthAnalyzer()
                    ScanEngine._depth_analyzer_instance = self.depth_analyzer
                    print("✅✅ OrderBookDepthAnalyzer initialized")
                except Exception as e:
                    print(f"⚠️ DepthAnalyzer init failed: {e}")
                    self.depth_analyzer = None
            else:
                self.depth_analyzer = ScanEngine._depth_analyzer_instance
                print("   Using existing OrderBookDepthAnalyzer")
        else:
            self.depth_analyzer = None
        
        # Expiry Selector
        self.expiry_selector = ExpirySelector() if EXPIRY_SELECTOR_AVAILABLE else None
        if self.expiry_selector:
            print("✅ ExpirySelector initialized")
        
        # Symbol lists
        self.index_symbols = ["NIFTY", "BANKNIFTY", "FINNIFTY", "SENSEX", "MIDCPNIFTY"]
        self.commodity_symbols = ["GOLD", "SILVER", "CRUDEOIL", "COPPER", "NATURALGAS", "ZINC", "LEAD", "ALUMINIUM", "NICKEL"]
        
        self.edge_weights = {"breakout": 0.30, "volatility": 0.20, "volume": 0.15, "momentum": 0.20, "structure": 0.15}
        self.institutional_weight = 1.05
        self.prime_time_weight = 1.03
        self.volume_weight = 1.05
        self.vol_multipliers = {"normal": 1.0, "expansion": 1.3, "crush": 0.7}
        
        self.base_thresholds = {
            "INDEX": INDEX_EDGE_THRESHOLD,
            "BANKNIFTY_LIVE": BANKNIFTY_LIVE_THRESHOLD,
            "BANKNIFTY_MOCK": 0.48,
            "COMMODITY_FUTURE": COMMODITY_EDGE_THRESHOLD,
            "COMMODITY_OPTIONS": OPTIONS_EDGE_THRESHOLD
        }
        
        self.min_edge = 0.35
        self.MIN_CAPITAL_PROTECTION_EDGE = 0.35
        
        self.trade_history = []
        self.learning_stats = {
            "total_trades": 0,
            "winning_trades": 0,
            "losing_trades": 0,
            "last_learning": None
        }
        
        self.heatmap = HEATMAP
        
        print("\n" + "="*100)
        print("🚀 SCAN ENGINE INITIALIZED - WITH CENTRAL DECISION BRAIN (MASTER INTELLIGENCE)")
        print("="*100)
        print(f"   Index Options Threshold: {INDEX_EDGE_THRESHOLD}")
        print(f"   Bank Nifty Live Threshold: {BANKNIFTY_LIVE_THRESHOLD}")
        print(f"   Commodity Futures Threshold: {COMMODITY_EDGE_THRESHOLD}")
        print(f"   Commodity Options Threshold: {OPTIONS_EDGE_THRESHOLD}")
        print(f"   CentralDecisionBrain: {'✅ ACTIVE' if self.central_brain else '❌'} (MASTER INTELLIGENCE)")
        print(f"   OptionsMoneyBrain: {'✅' if self.options_brain else '❌'} (CORE EDGE)")
        print(f"   BossRiskEngine: {'✅ ACTIVE' if self.risk_engine else '❌'} (FINAL RISK LAYER)")
        print(f"🔥🔥🔥 PSYCHOLOGY FIREWALL: {'✅ ACTIVE' if self.expiry_filter else '❌'} (LAYER 0)")
        print(f"🔥🔥🔥 GAMMA ENGINE: {'✅' if self.gamma_engine else '❌'}")
        print(f"🔥🔥🔥🔥 LIQUIDITY ENGINE: {'✅' if self.liquidity_engine else '❌'}")
        print(f"🔥🔥🔥🔥🔥 GRAVITY ENGINE: {'✅' if self.gravity_engine else '❌'}")
        print(f"🔥🔥🔥🔥🔥🔥 INSTRUMENT RESOLVER: {'✅' if self.instrument_resolver else '❌'}")
        print(f"🔥🔥🔥🔥🔥🔥🔥 EXPIRY SELECTOR: {'✅' if self.expiry_selector else '❌'}")
        print(f"🔥🔥🔥🔥🔥🔥🔥🔥 EXPIRY INTELLIGENCE: {'✅ ACTIVE' if self.expiry_ai else '❌'} (LAYER 1)")
        print(f"🔥🔥🔥🔥🔥🔥🔥🔥🔥 MARKET EDGE INTELLIGENCE: {'✅ ACTIVE' if self.edge_engine else '❌'} (LAYER 2)")
        print(f"🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥 PRICE VALIDATOR: {'✅ ACTIVE' if self.validator else '❌'} (LAYER 3)")
        print(f"🎯🎯🎯 STRIKE SELECTOR: {'✅' if STRIKE_SELECTOR_AVAILABLE else '❌'} (LAYER 4)")
        print(f"⚡ ULTRA FAST CHAIN FETCHER: Will init when adapter is set (11 STRIKES)")
        print("="*100)
        print("📐 RULE: CentralDecisionBrain = MASTER | OptionsMoneyBrain = CORE EDGE | BossRiskEngine = FINAL RISK")
        print("🔥 FINAL CALL FLOW: Central Brain → Money Brain → Risk Engine → TRADE")
        print("="*100)

    # ======================================================================
    # 🔥 CRITICAL FIX: SET LIVE ADAPTER WITH FORCE INITIALIZATION
    # ======================================================================
    
    def set_live_adapter(self, adapter):
        """Set live adapter and initialize ultra fast chain fetcher"""
        self.live_adapter = adapter
        
        # 🔥 CRITICAL FIX: Force create chain fetcher with adapter
        if adapter and not self.chain_fetcher:
            try:
                self.chain_fetcher = UltraFastChainFetcher(adapter)
                print(f"\n{'='*60}")
                print(f"   🔥🔥🔥 ULTRA FAST CHAIN FETCHER INITIALIZED")
                print(f"   ✅ Fetcher ready for ALL symbols:")
                print(f"      - Index: {len(self.index_symbols)} symbols (NIFTY, BANKNIFTY, FINNIFTY, etc.)")
                print(f"      - Commodity: {len(self.commodity_symbols)} symbols")
                print(f"   ✅ Window: 11 strikes (ATM ±5)")
                print(f"   ✅ Cache: 15 seconds TTL (RATE LIMIT SAFE)")
                print(f"   ✅ Adapter status: {'LOGGED IN' if hasattr(adapter, 'logged_in') and adapter.logged_in else 'CONNECTED'}")
                print(f"   🚀 FAST MODE: DIRECT FETCHER -> NO DELAY")
                print(f"{'='*60}\n")
                
                # Verify fetcher is working
                self._verify_chain_fetcher()
                
            except Exception as e:
                print(f"   ⚠️ Chain fetcher initialization failed: {e}")
                self.chain_fetcher = None
        else:
            # Log current status
            if self.chain_fetcher:
                print(f"\n   ✅ Chain fetcher already initialized, using existing")
                print(f"   📊 Stats: {self.chain_fetcher.get_stats()}\n")
            elif not adapter:
                print(f"\n   ⚠️ No adapter provided - chain fetcher not initialized\n")
        
        # Connect to OptionsMoneyBrain
        if hasattr(self, 'options_brain') and self.options_brain and hasattr(self.options_brain, 'set_live_adapter'):
            self.options_brain.set_live_adapter(adapter)
            print(f"   ✅ OptionsMoneyBrain connected")
        
        # Connect to BossRiskEngine
        if hasattr(self, 'risk_engine') and self.risk_engine and hasattr(self.risk_engine, 'set_live_adapter'):
            self.risk_engine.set_live_adapter(adapter)
            print(f"   ✅ BossRiskEngine connected")
        
        # Connect depth analyzer
        if hasattr(self, 'depth_analyzer') and self.depth_analyzer and hasattr(self.depth_analyzer, 'set_live_adapter'):
            self.depth_analyzer.set_live_adapter(adapter)
            print(f"   ✅ DepthAnalyzer connected")
        
        # Connect gamma engine
        if hasattr(self, 'gamma_engine') and self.gamma_engine and hasattr(self.gamma_engine, 'set_chain_fetcher'):
            self.gamma_engine.set_chain_fetcher(self.chain_fetcher)
            print(f"   ✅ GammaEngine connected to chain fetcher")
        
        # Connect strike selector
        if STRIKE_SELECTOR_AVAILABLE and strike_selector and hasattr(strike_selector, 'set_live_adapter'):
            strike_selector.set_live_adapter(adapter)
            print(f"   ✅ StrikeSelector connected to live adapter")
        
        # Connect edge engine
        if self.edge_engine and hasattr(self.edge_engine, 'set_live_adapter'):
            self.edge_engine.set_live_adapter(adapter)
            print(f"   ✅ MarketEdgeIntelligence connected to live adapter")
        
        # Connect validator
        if self.validator and hasattr(self.validator, 'set_live_adapter'):
            self.validator.set_live_adapter(adapter)
            print(f"   ✅ OptionPriceValidator connected to live adapter")
        
        # 🔥 FINAL CONFIRMATION
        status = "✅ LOGGED IN" if hasattr(adapter, 'logged_in') and adapter.logged_in else "⏳ NOT LOGGED IN"
        print(f"\n{'='*60}")
        print(f"📡 LIVE ADAPTER CONFIGURATION COMPLETE")
        print(f"   Adapter: {adapter.__class__.__name__}")
        print(f"   Status: {status}")
        print(f"   Chain Fetcher: {'✅ READY' if self.chain_fetcher else '❌ NOT INITIALIZED'}")
        print(f"   Risk Engine: {'✅ ACTIVE' if self.risk_engine else '❌'}")
        print(f"{'='*60}\n")
    
    def _verify_chain_fetcher(self) -> bool:
        """Verify chain fetcher is properly initialized and working"""
        if not self.chain_fetcher:
            print("   ❌ Chain fetcher not initialized")
            return False
        
        # Test fetch for NIFTY (or BANKNIFTY)
        try:
            test_symbol = "NIFTY"
            test_spot = 19500  # Mock spot for testing
            
            print(f"   🔍 Testing chain fetcher with {test_symbol}...")
            result = self.chain_fetcher.fetch_chain(test_symbol, test_spot, force_refresh=True)
            
            if result and result.get("chain"):
                strike_count = len(result.get("chain", []))
                fetch_time = result.get("fetch_time_ms", 0)
                print(f"   ✅ Chain fetcher verified: {strike_count} strikes fetched in {fetch_time}ms")
                print(f"   📊 Cache stats: {self.chain_fetcher.get_stats()}")
                return True
            else:
                print("   ❌ Chain fetcher test failed - no data returned")
                return False
        except Exception as e:
            print(f"   ❌ Chain fetcher test error: {e}")
            return False
    
    def force_chain_fetcher_init(self, adapter=None):
        """Force initialize chain fetcher with adapter"""
        adapter_to_use = adapter or self.live_adapter
        
        if not adapter_to_use:
            print("❌ No adapter available to initialize chain fetcher")
            return False
        
        try:
            self.chain_fetcher = UltraFastChainFetcher(adapter_to_use)
            print(f"✅ Chain fetcher force initialized")
            
            # Verify it's working
            return self._verify_chain_fetcher()
        except Exception as e:
            print(f"❌ Failed to force initialize chain fetcher: {e}")
            return False
    
    def get_chain_fetcher_stats(self) -> Dict:
        """Get chain fetcher statistics"""
        if self.chain_fetcher:
            return self.chain_fetcher.get_stats()
        return {"error": "Chain fetcher not initialized"}
    
    def clear_chain_cache(self):
        """Clear the chain cache"""
        if self.chain_fetcher:
            self.chain_fetcher.clear_cache()
            print("✅ Chain cache cleared")
        else:
            print("⚠️ Chain fetcher not initialized")

    # ======================================================================
    # HELPER METHODS
    # ======================================================================
    
    def _calculate_days_to_expiry(self, symbol: str, snapshot: Dict) -> int:
        """Calculate days remaining to expiry"""
        try:
            from datetime import datetime
            
            # Get expiry from snapshot or config
            expiry_str = snapshot.get("expiry") or self.config.get("expiry")
            
            if expiry_str:
                # Parse expiry date (supports multiple formats)
                if isinstance(expiry_str, str):
                    for fmt in ["%Y-%m-%d", "%d%b%Y", "%d-%b-%Y", "%Y%m%d"]:
                        try:
                            expiry_date = datetime.strptime(expiry_str, fmt)
                            break
                        except ValueError:
                            continue
                    else:
                        return self._get_default_days_to_expiry(symbol)
                else:
                    expiry_date = expiry_str
            else:
                return self._get_default_days_to_expiry(symbol)
            
            today = datetime.now()
            days = (expiry_date - today).days
            
            return max(0, min(days, 30))
            
        except Exception as e:
            logger.debug(f"Days to expiry calculation error: {e}")
            return self._get_default_days_to_expiry(symbol)
    
    def _get_default_days_to_expiry(self, symbol: str) -> int:
        """Get default days to expiry based on symbol"""
        from datetime import datetime, timedelta
        
        today = datetime.now()
        
        if symbol in ["NIFTY", "BANKNIFTY", "FINNIFTY"]:
            days_to_thursday = (3 - today.weekday()) % 7
            if days_to_thursday == 0:
                days_to_thursday = 7
            return days_to_thursday
        else:
            return 15
    
    def _get_iv_level(self, snapshot: Dict) -> float:
        """Extract IV level from snapshot (normalized to 0-1 range)"""
        iv = snapshot.get("iv", 0.20)
        
        # Convert percentage to decimal if needed
        if iv > 1:
            iv = iv / 100
        
        return max(0.05, min(iv, 0.60))
    
    def _get_intraday_volatility(self, snapshot: Dict) -> float:
        """Extract intraday volatility (ATR/price ratio)"""
        volatility = snapshot.get("intraday_volatility", 0.5)
        
        # If not provided, calculate from high/low if available
        if volatility == 0.5 and snapshot.get("high") and snapshot.get("low") and snapshot.get("ltp"):
            high = snapshot.get("high")
            low = snapshot.get("low")
            ltp = snapshot.get("ltp")
            if ltp > 0:
                volatility = (high - low) / ltp
        
        return max(0.1, min(volatility, 3.0))
    
    def _get_trend_strength(self, snapshot: Dict) -> float:
        """Extract trend strength"""
        trend_strength = snapshot.get("trend_strength", 0.0)
        
        # If not provided, calculate from price action
        if trend_strength == 0.0 and snapshot.get("close") and snapshot.get("open"):
            close = snapshot.get("close")
            open_price = snapshot.get("open")
            if open_price > 0:
                trend_strength = abs(close - open_price) / open_price * 10
        
        return max(0.0, min(trend_strength, 1.0))
    
    def _check_expiry_filter(self, snapshot: Dict) -> Optional[Dict[str, Any]]:
        """Check expiry strategy filter (PSYCHOLOGY FIREWALL)"""
        if not self.expiry_filter:
            return None
        
        try:
            days_to_expiry = self._calculate_days_to_expiry(
                snapshot.get("symbol", "NIFTY"), 
                snapshot
            )
            iv_level = self._get_iv_level(snapshot)
            intraday_volatility = self._get_intraday_volatility(snapshot)
            market_trend_strength = self._get_trend_strength(snapshot)
            current_hour = datetime.now().hour
            
            eligibility = self.expiry_filter.evaluate(
                days_to_expiry=days_to_expiry,
                iv_level=iv_level,
                intraday_volatility=intraday_volatility,
                market_trend_strength=market_trend_strength,
                current_hour=current_hour
            )
            
            print(f"\n{'='*60}")
            print(f"🧠 LAYER 0: PSYCHOLOGY FIREWALL")
            print(f"   Phase: {eligibility.expiry_phase}")
            print(f"   Days to expiry: {days_to_expiry}")
            print(f"   IV Level: {iv_level:.1%}")
            print(f"   Volatility: {intraday_volatility:.2f}")
            print(f"   Trend Strength: {market_trend_strength:.2f}")
            print(f"   Allowed: {eligibility.allowed_strategies}")
            print(f"   Forbidden: {eligibility.forbidden_strategies[:3]}...")
            print(f"   Force No Trade: {eligibility.force_no_trade}")
            print(f"   Reason: {eligibility.reason[:100]}...")
            
            snapshot["expiry_filter_eligibility"] = eligibility
            
            if eligibility.force_no_trade:
                warning_msg = self.expiry_filter.get_warning_message(eligibility)
                if warning_msg:
                    print(warning_msg)
                
                logger.info(f"🚫 PSYCHOLOGY FIREWALL BLOCKED: {eligibility.reason}")
                
                return {
                    "status": "WAIT",
                    "reason": "EXPIRY_STRATEGY_FILTER_BLOCK",
                    "eligibility": eligibility.to_dict(),
                    "symbol": snapshot.get("symbol", "UNKNOWN"),
                    "spot": snapshot.get("ltp", 0),
                    "timestamp": datetime.now().isoformat()
                }
            
            return None
            
        except Exception as e:
            logger.error(f"❌ Expiry filter error: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def _get_asset_class(self, symbol: str) -> str:
        if symbol in self.index_symbols:
            return "INDEX"
        elif symbol in self.commodity_symbols:
            return "COMMODITY"
        return "UNKNOWN"
    
    def _get_live_price(self, symbol: str, snapshot: Optional[Dict] = None) -> float:
        if snapshot:
            return snapshot.get("ltp") or snapshot.get("spot") or snapshot.get("last_price") or 0
        if self.live_adapter:
            try:
                data = self.live_adapter.get_market_snapshot(symbol)
                if data:
                    return data.get("ltp") or data.get("spot") or data.get("last_price") or 0
            except:
                pass
        return 0.0
    
    def _calculate_volatility(self, symbol: str, snapshot: Optional[Dict] = None) -> float:
        if snapshot and snapshot.get("volatility"):
            return snapshot.get("volatility")
        if symbol in COMMODITY_HISTORY:
            history = COMMODITY_HISTORY[symbol]
            atr = history.get_atr()
            spot = self._get_live_price(symbol, snapshot)
            if spot > 0:
                return atr / spot
        return 0.15
    
    def get_edge_threshold(self, asset_class: str, instrument_type: str = "FUTURE", symbol: str = None, volatility: float = None) -> float:
        if asset_class == "INDEX":
            base = self.base_thresholds["INDEX"]
        elif asset_class == "COMMODITY":
            base = self.base_thresholds["COMMODITY_OPTIONS"] if instrument_type == "OPTION" else self.base_thresholds["COMMODITY_FUTURE"]
        else:
            base = 0.65
        
        if volatility is None:
            volatility = 0.15
        
        adjusted = base + (volatility * 0.02)
        return round(max(0.20, min(0.70, adjusted)), 3)
    
    def _get_expected_move(self, spot: float, atr: float, vol_regime: str = "normal") -> float:
        return atr * self.vol_multipliers.get(vol_regime, 1.0)
    
    def calculate_atr(self, symbol: str) -> float:
        if symbol in COMMODITY_HISTORY:
            return COMMODITY_HISTORY[symbol].get_atr()
        return 100

    # ======================================================================
    # REAL DATA FETCHING
    # ======================================================================
    
    def get_real_banknifty_data(self) -> Dict[str, Any]:
        if not self.nse_fetcher or not ENABLE_LIVE_DATA:
            return None
        try:
            if hasattr(self.nse_fetcher, 'get_banknifty_spot'):
                data = self.nse_fetcher.get_banknifty_spot()
            else:
                if self.live_adapter:
                    return self.live_adapter.get_market_snapshot("BANKNIFTY")
                return None
            
            if data and 'spot' in data:
                return {
                    "symbol": "BANKNIFTY",
                    "spot": data['spot'],
                    "open": data.get('open', data['spot'] - 50),
                    "high": data.get('high', data['spot'] + 100),
                    "low": data.get('low', data['spot'] - 100),
                    "close": data['spot'],
                    "volume": data.get('volume', 500000),
                    "timestamp": datetime.now().isoformat(),
                    "data_source": "NSE_LIVE",
                    "segment": "INDEX",
                    "live_data": True,
                    "volatility": 0.15
                }
        except:
            return None
        return None

    # ======================================================================
    # ULTRA FAST CHAIN FETCHING METHOD - NO DIRECT API CALLS
    # ======================================================================
    
    def _fetch_ultra_fast_chain(self, symbol: str, spot: float, force_refresh: bool = False) -> Dict[str, Any]:
        """Fetch chain using ultra fast fetcher - NO DIRECT API CALLS"""
        if not self.chain_fetcher:
            print(f"   ⚠️ Chain fetcher not initialized! Using fallback (SLOW MODE)")
            # 🔥 CRITICAL: Even fallback should use chain fetcher if available
            if self.live_adapter:
                print(f"   🔥 Attempting to initialize fetcher now...")
                self.chain_fetcher = UltraFastChainFetcher(self.live_adapter)
                if not self.chain_fetcher:
                    return {
                        "chain": [],
                        "strikes": [],
                        "atm": self._calculate_atm(symbol, spot),
                        "fetch_time_ms": 0,
                        "strike_count": 0,
                        "error": "FETCHER_NOT_INITIALIZED"
                    }
            else:
                return {
                    "chain": [],
                    "strikes": [],
                    "atm": self._calculate_atm(symbol, spot),
                    "fetch_time_ms": 0,
                    "strike_count": 0,
                    "error": "NO_ADAPTER_AVAILABLE"
                }
        
        # Use the fetcher exclusively
        return self.chain_fetcher.fetch_chain(symbol, spot, force_refresh)
    
    def _calculate_atm(self, symbol: str, spot: float) -> float:
        """Calculate ATM strike based on symbol"""
        if symbol == "BANKNIFTY":
            interval = 100
        elif symbol in ["NIFTY", "FINNIFTY"]:
            interval = 50
        else:
            interval = 100 if symbol in self.commodity_symbols else 50
        return round(spot / interval) * interval

    # ======================================================================
    # COMMODITY EDGE ENGINE
    # ======================================================================
    
    def calculate_commodity_edge(self, snapshot: Dict[str, Any]) -> float:
        high = snapshot.get("high", 0)
        low = snapshot.get("low", 0)
        close = snapshot.get("close", 0)
        volume = snapshot.get("volume", 0)
        symbol = snapshot.get("symbol", "GOLD")
        prev_close = snapshot.get("prev_close", close)
        
        atr = self.calculate_atr(symbol)
        avg_volume = COMMODITY_HISTORY[symbol].get_avg_volume() if symbol in COMMODITY_HISTORY else 50000
        
        edge = 0.05
        
        if close >= high * 0.999 or close <= low * 1.001:
            edge += 0.20
        
        if atr > 0:
            vol_ratio = min((high - low) / atr, 5.0)
            edge += vol_ratio * 0.08
        
        if avg_volume > 0:
            volume_factor = min(volume / avg_volume, 5.0)
            edge += volume_factor * 0.05
        
        if datetime.now().hour >= 19:
            edge += 0.05
        
        if prev_close > 0:
            price_change = (close - prev_close) / prev_close
            if price_change < -0.005:
                edge -= 0.15
            elif price_change < -0.002:
                edge -= 0.08
            elif price_change < 0.001:
                edge -= 0.03
        
        if symbol not in COMMODITY_HISTORY:
            COMMODITY_HISTORY[symbol] = PriceHistory()
        COMMODITY_HISTORY[symbol].add(high, low, close, volume)
        
        return max(0, min(edge, 0.75))

    # ======================================================================
    # EXPIRY BLOCK
    # ======================================================================
    
    def _check_expiry_block(self, context: Dict) -> bool:
        if not self.expiry_governor:
            return True
        try:
            decision = self.expiry_governor.evaluate(context)
            return decision.get("allowed", True) and decision.get("decision") != "NO_TRADE"
        except:
            return True

    # ======================================================================
    # OBSERVER PATTERN DETECTION
    # ======================================================================
    
    def _observe_chain_patterns(self, symbol: str, spot: float, chain: List[Dict], context: Dict) -> Dict[str, Any]:
        if not self.chain_observer:
            return {}
        
        try:
            strike_step = 100 if symbol == "BANKNIFTY" else 50
            expiry = context.get("expiry")
            if not expiry and chain and len(chain) > 0:
                expiry = chain[0].get("expiry")
            
            observation = self.chain_observer.observe(
                spot=spot,
                chain=chain,
                strike_step=strike_step,
                expiry=expiry
            )
            
            if observation:
                print(f"   🔍 Chain Observer detected:")
                if observation.get("atm_gravity"):
                    print(f"      ATM Gravity: {observation['atm_gravity']}")
                if observation.get("call_writers"):
                    print(f"      CALL Writers at: {observation['call_writers']}")
                if observation.get("put_writers"):
                    print(f"      PUT Writers at: {observation['put_writers']}")
                if observation.get("pinning"):
                    print(f"      PINNING: {observation['pinning']}")
                if observation.get("trap"):
                    print(f"      TRAP: {observation['trap']}")
            
            return observation or {}
        except Exception as e:
            print(f"   ⚠️ Chain observation error: {e}")
            return {}

    # ======================================================================
    # INSTITUTIONAL LIQUIDITY ANALYSIS
    # ======================================================================
    
    def _analyze_liquidity(self, symbol: str, chain: List[Dict], spot: float) -> Dict[str, Any]:
        if not self.liquidity_engine:
            return {}
        
        try:
            if hasattr(self.liquidity_engine, 'analyze'):
                liquidity = self.liquidity_engine.analyze(symbol=symbol, chain=chain, spot=spot)
            else:
                return {}
            
            if liquidity:
                print(f"   💧 Liquidity Engine detected:")
                if liquidity.get("smart_money_flow"):
                    print(f"      Smart Money Flow: {liquidity['smart_money_flow']}")
                if liquidity.get("liquidity_pools"):
                    print(f"      Liquidity Pools at: {liquidity['liquidity_pools']}")
            
            return liquidity or {}
        except Exception as e:
            print(f"   ⚠️ Liquidity analysis error: {e}")
            return {}

    # ======================================================================
    # STRIKE GRAVITY ANALYSIS
    # ======================================================================
    
    def _analyze_strike_gravity(self, symbol: str, chain: List[Dict], spot: float) -> Dict[str, Any]:
        if not self.gravity_engine:
            return {}
        
        try:
            if hasattr(self.gravity_engine, 'analyze'):
                gravity = self.gravity_engine.analyze(chain=chain, spot=spot)
            else:
                return {}
            
            if gravity:
                print(f"   🌍 Strike Gravity Engine detected:")
                if gravity.get("gravity_center"):
                    print(f"      Gravity Center: {gravity['gravity_center']}")
                if gravity.get("gravity_score"):
                    print(f"      Gravity Score: {gravity['gravity_score']}")
                if gravity.get("top_strikes"):
                    print(f"      Top Strikes: {gravity['top_strikes']}")
            
            return gravity or {}
        except Exception as e:
            print(f"   ⚠️ Strike gravity analysis error: {e}")
            return {}

    # ======================================================================
    # GAMMA PROFILE GENERATION (INDEX OPTIONS ONLY)
    # ======================================================================
    
    def _generate_gamma_profile(self, symbol: str, spot: float, option_chain: List[Dict], days_to_expiry: Optional[int] = None) -> Optional[Any]:
        if symbol not in self.index_symbols:
            return None
        
        if not self.gamma_engine:
            return None
        
        if not option_chain:
            return None
        
        try:
            if days_to_expiry is None:
                days_to_expiry = 7
            
            profile = self.gamma_engine.generate_gamma_profile(
                underlying=symbol,
                spot_price=spot,
                option_chain=option_chain,
                days_to_expiry=days_to_expiry
            )
            
            print(f"   🎯 Gamma profile generated for {symbol} (INDEX OPTION)")
            print(f"      Regime: {profile.regime.value}")
            if profile.zero_gex_level:
                print(f"      Zero GEX: {profile.zero_gex_level:.2f}")
            if profile.max_pain:
                print(f"      Max Pain: {profile.max_pain:.2f}")
            
            return profile
        except Exception as e:
            print(f"   ⚠️ Gamma profile generation failed: {e}")
            return None

    # ======================================================================
    # HEATMAP INGESTION
    # ======================================================================
    
    def _ingest_to_heatmap(self, symbol: str, spot: float, chain: List[Dict], atm_strike: float, 
                          observation: Dict[str, Any], gamma_profile: Any, liquidity: Dict[str, Any],
                          gravity: Dict[str, Any]) -> None:
        if not self.heatmap:
            return
        
        try:
            signals = {
                "call_writers_count": len(observation.get("call_writers", [])),
                "put_writers_count": len(observation.get("put_writers", [])),
                "has_pinning": 1 if observation.get("pinning") else 0,
                "has_trap": 1 if observation.get("trap") else 0,
                "atm_gravity": observation.get("atm_gravity", 0),
                "smart_money_flow": liquidity.get("smart_money_flow", 0) if liquidity else 0,
                "gravity_score": gravity.get("gravity_score", 0) if gravity else 0,
            }
            
            strikes = [c["strike"] for c in chain] if chain else []
            
            if not strikes:
                return
            
            gamma_info = None
            if gamma_profile:
                gamma_info = {
                    "regime": gamma_profile.regime.value if hasattr(gamma_profile, 'regime') else "UNKNOWN",
                    "zero_gex": gamma_profile.zero_gex_level if hasattr(gamma_profile, 'zero_gex_level') else None
                }
            
            self.heatmap.ingest(
                ts=datetime.now(),
                symbol=symbol,
                spot=spot,
                atm=atm_strike,
                strikes=strikes,
                signals=signals,
                gamma_info=gamma_info,
                liquidity_info=liquidity,
                gravity_info=gravity
            )
            
            print(f"   🔥 Heatmap ingested: {symbol} | {len(strikes)} strikes | patterns: {signals['call_writers_count']}C/{signals['put_writers_count']}P")
        except Exception as e:
            print(f"   ⚠️ Heatmap ingestion error: {e}")
    
    def _apply_heatmap_boost(self, current_edge: float, symbol: str = None) -> float:
        if not self.heatmap:
            return current_edge
        
        try:
            boost = self.heatmap.boost_if_repeated(symbol=symbol)
            if boost > 0:
                boosted_edge = current_edge + boost
                boosted_edge = max(0.1, min(0.95, boosted_edge))
                print(f"   🔥🔥 HEATMAP BOOST: +{boost:.3f} → {current_edge:.3f} → {boosted_edge:.3f}")
                return boosted_edge
            return current_edge
        except Exception as e:
            print(f"   ⚠️ Heatmap boost error: {e}")
            return current_edge

    # ======================================================================
    # MARKET MEMORY LEARNING
    # ======================================================================
    
    def learn_from_trade(self, trade_result: Dict[str, Any]):
        if not self.market_memory:
            return False
        
        try:
            print(f"\n🧠 MarketMemory learning from trade: {trade_result.get('symbol', 'UNKNOWN')}")
            
            if not trade_result.get("entry_price") or not trade_result.get("exit_price"):
                return False
            
            if "pnl" not in trade_result:
                entry = trade_result.get("entry_price", 0)
                exit_price = trade_result.get("exit_price", 0)
                quantity = trade_result.get("quantity", 1)
                trade_result["pnl"] = (exit_price - entry) * quantity if trade_result.get("direction") != "SHORT" else (entry - exit_price) * quantity
            
            if "win" not in trade_result:
                trade_result["win"] = trade_result.get("pnl", 0) > 0
            
            self.learning_stats["total_trades"] += 1
            if trade_result["win"]:
                self.learning_stats["winning_trades"] += 1
            else:
                self.learning_stats["losing_trades"] += 1
            self.learning_stats["last_learning"] = datetime.now().isoformat()
            
            self.trade_history.append(trade_result)
            
            if hasattr(self.market_memory, 'learn_from_trade'):
                learning_result = self.market_memory.learn_from_trade(trade_result)
            elif hasattr(self.market_memory, 'record_trade'):
                learning_result = self.market_memory.record_trade(trade_result)
            else:
                learning_result = None
            
            if learning_result:
                print(f"   ✅ Learning complete - patterns updated")
                return True
            else:
                print(f"   ✅ Trade recorded in MarketMemory")
                return True
        except Exception as e:
            print(f"   ❌ MarketMemory learning error: {e}")
            return False

    # ======================================================================
    # TRADE RECORDING METHODS
    # ======================================================================
    
    def record_trade_entry(self, trade: Dict[str, Any]) -> str:
        trade_id = f"TRADE_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{random.randint(100, 999)}"
        trade["trade_id"] = trade_id
        trade["entry_time"] = datetime.now().isoformat()
        trade["status"] = "OPEN"
        self.trade_history.append(trade)
        
        if self.market_memory and hasattr(self.market_memory, 'record_trade_entry'):
            try:
                self.market_memory.record_trade_entry(trade)
            except:
                pass
        return trade_id
    
    def record_trade_exit(self, trade_id: str, exit_price: float, exit_reason: str = "TARGET") -> Optional[Dict]:
        trade = None
        for t in self.trade_history:
            if t.get("trade_id") == trade_id and t.get("status") == "OPEN":
                trade = t
                break
        
        if not trade:
            print(f"⚠️ Trade {trade_id} not found or already closed")
            return None
        
        entry = trade["entry_price"]
        quantity = trade.get("quantity", 1)
        
        if trade.get("direction") == "LONG":
            pnl = (exit_price - entry) * quantity
        else:
            pnl = (entry - exit_price) * quantity
        
        trade_result = {
            "trade_id": trade_id,
            "symbol": trade["symbol"],
            "strategy": trade.get("strategy", "UNKNOWN"),
            "direction": trade.get("direction", "LONG"),
            "entry_price": entry,
            "exit_price": exit_price,
            "quantity": quantity,
            "pnl": pnl,
            "win": pnl > 0,
            "entry_time": trade["entry_time"],
            "exit_time": datetime.now().isoformat(),
            "exit_reason": exit_reason,
            "edge_at_entry": trade.get("edge", 0),
            "market_regime": trade.get("market_regime", self.current_regime),
            "strike": trade.get("strike"),
            "strike_type": trade.get("strike_type"),
            "option_ltp": trade.get("option_ltp")
        }
        
        trade["status"] = "CLOSED"
        trade["exit_price"] = exit_price
        trade["exit_time"] = trade_result["exit_time"]
        trade["pnl"] = pnl
        trade["win"] = pnl > 0
        
        self.learn_from_trade(trade_result)
        return trade_result
    
    def get_learning_stats(self) -> Dict[str, Any]:
        stats = self.learning_stats.copy()
        
        if self.learning_stats["total_trades"] > 0:
            stats["win_rate"] = (self.learning_stats["winning_trades"] / self.learning_stats["total_trades"]) * 100
        else:
            stats["win_rate"] = 0
        
        if self.market_memory and hasattr(self.market_memory, 'get_stats'):
            try:
                stats["memory"] = self.market_memory.get_stats()
            except:
                pass
        
        if self.chain_fetcher and hasattr(self.chain_fetcher, 'get_stats'):
            stats["chain_fetcher"] = self.chain_fetcher.get_stats()
        
        if self.gamma_engine and hasattr(self.gamma_engine, 'get_status'):
            try:
                stats["gamma_engine"] = self.gamma_engine.get_status()
            except:
                pass
        
        if self.heatmap and hasattr(self.heatmap, 'get_stats'):
            try:
                stats["heatmap"] = self.heatmap.get_stats()
            except:
                pass
        
        if self.expiry_ai and hasattr(self.expiry_ai, 'get_stats'):
            try:
                stats["expiry_intelligence"] = self.expiry_ai.get_stats()
            except:
                pass
        
        if self.edge_engine and hasattr(self.edge_engine, 'get_stats'):
            try:
                stats["market_edge_intelligence"] = self.edge_engine.get_stats()
            except:
                pass
        
        if self.validator and hasattr(self.validator, 'get_stats'):
            try:
                stats["price_validator"] = self.validator.get_stats()
            except:
                pass
        
        if self.central_brain and hasattr(self.central_brain, 'get_stats'):
            try:
                stats["central_brain"] = self.central_brain.get_stats()
            except:
                pass
        
        if self.risk_engine and hasattr(self.risk_engine, 'get_stats'):
            try:
                stats["risk_engine"] = self.risk_engine.get_stats()
            except:
                pass
        
        return stats

    # ======================================================================
    # 🔥🔥🔥 ENRICHMENT LAYERS (ADDED)
    # ======================================================================
    
    def _enrich_with_chain_analysis(self, ctx: Dict) -> Dict:
        """🔥 Layer 1: Chain Observer Pattern Detection"""
        if not self.chain_observer:
            return ctx
        
        try:
            chain = ctx.get("option_chain", [])
            if not chain:
                return ctx
            
            spot = ctx.get("spot", 0)
            symbol = ctx.get("symbol", "NIFTY")
            strike_step = 100 if symbol == "BANKNIFTY" else 50
            
            # Call analyze() method (renamed from observe)
            chain_analysis = self.chain_observer.analyze(
                chain_data=chain,
                spot=spot,
                strike_step=strike_step,
                expiry=ctx.get("expiry")
            )
            
            if chain_analysis:
                ctx["chain_analysis"] = chain_analysis
                print(f"   ✅ Chain Observer: Pattern={chain_analysis.pattern.value if hasattr(chain_analysis, 'pattern') else 'UNKNOWN'}")
                print(f"      Direction Bias: {chain_analysis.direction_bias.value if hasattr(chain_analysis, 'direction_bias') else 'NEUTRAL'}")
                print(f"      Confidence Boost: +{chain_analysis.confidence_boost:.2f}")
                print(f"      PCR: {chain_analysis.pcr_oi if hasattr(chain_analysis, 'pcr_oi') else 'N/A'}")
                print(f"      Trap Risk: {chain_analysis.trap_risk.value if hasattr(chain_analysis, 'trap_risk') else 'NONE'}")
            
            return ctx
        except Exception as e:
            print(f"   ⚠️ Chain Observer error: {e}")
            return ctx
    
    def _enrich_with_expiry_intelligence(self, ctx: Dict) -> Dict:
        """🔥 Layer 2: Expiry Intelligence - Pro-Desk AI"""
        if not self.expiry_ai:
            return ctx
        
        try:
            expiry_ctx = {
                "symbol": ctx.get("symbol", "NIFTY"),
                "spot": ctx.get("spot", 0),
                "chain": ctx.get("option_chain", []),
                "expiry": ctx.get("expiry"),
                "days_to_expiry": ctx.get("days_to_expiry", 7),
                "iv": ctx.get("iv", 0.20),
                "volatility": ctx.get("volatility", 0.15)
            }
            
            expiry_analysis = self.expiry_ai.analyze(expiry_ctx)
            
            if expiry_analysis:
                ctx["expiry_analysis"] = expiry_analysis
                print(f"   ✅ Expiry Intelligence: Score={expiry_analysis.get('score', 0):.3f}")
                print(f"      Recommendation: {expiry_analysis.get('recommendation', 'NEUTRAL')}")
                print(f"      Selected Expiry: {expiry_analysis.get('selected_expiry', 'N/A')}")
                
                if expiry_analysis.get("selected_expiry") and expiry_analysis.get("selected_expiry") != ctx.get("expiry"):
                    print(f"      🔄 Updating expiry to: {expiry_analysis.get('selected_expiry')}")
                    ctx["expiry"] = expiry_analysis.get("selected_expiry")
                    ctx["days_to_expiry"] = expiry_analysis.get("days_to_expiry", 7)
            
            return ctx
        except Exception as e:
            print(f"   ⚠️ Expiry Intelligence error: {e}")
            return ctx
    
    def _enrich_with_market_edge(self, ctx: Dict) -> Dict:
        """🔥 Layer 3: Market Edge Intelligence"""
        if not self.edge_engine:
            return ctx
        
        try:
            edge_ctx = {
                "symbol": ctx.get("symbol", "NIFTY"),
                "spot": ctx.get("spot", 0),
                "chain": ctx.get("option_chain", []),
                "pcr": ctx.get("pcr", 1.0),
                "iv": ctx.get("iv", 0.20),
                "straddle": ctx.get("straddle", 0),
                "volatility": ctx.get("volatility", 0.15),
                "trend": ctx.get("trend", "NEUTRAL"),
                "momentum": ctx.get("momentum", 0)
            }
            
            market_edge = self.edge_engine.analyze(edge_ctx)
            
            if market_edge:
                ctx["market_edge"] = market_edge
                print(f"   ✅ Market Edge: Score={market_edge.get('score', 0):.3f}")
                print(f"      Direction: {market_edge.get('direction', 'NEUTRAL')}")
                print(f"      Confidence: {market_edge.get('confidence', 0):.3f}")
            
            return ctx
        except Exception as e:
            print(f"   ⚠️ Market Edge error: {e}")
            return ctx
    
    def _calculate_data_completeness(self, ctx: Dict) -> Dict:
        """🔥 Layer 4: Data Completeness Tracking"""
        chain = ctx.get("option_chain", [])
        spot = ctx.get("spot", 0)
        
        if not chain:
            return {"percent": 0, "chain_size": 0, "has_atm": False}
        
        total_strikes = len(chain)
        strikes_with_ltp = sum(1 for item in chain if item.get("ce_ltp", 0) > 0 or item.get("pe_ltp", 0) > 0)
        
        atm_strike = self._calculate_atm(ctx.get("symbol", "NIFTY"), spot)
        has_atm = any(abs(item.get("strike", 0) - atm_strike) < 1 for item in chain)
        
        completeness = {
            "percent": (strikes_with_ltp / total_strikes * 100) if total_strikes > 0 else 0,
            "chain_size": total_strikes,
            "strikes_with_ltp": strikes_with_ltp,
            "has_atm": has_atm,
            "ltp_completeness": (strikes_with_ltp / total_strikes * 100) if total_strikes > 0 else 0,
            "vol_completeness": 0,
            "oi_completeness": 0
        }
        
        print(f"   📊 Data Completeness: {completeness['percent']:.1f}% ({strikes_with_ltp}/{total_strikes} strikes)")
        print(f"      ATM Present: {'✅' if has_atm else '❌'}")
        
        return completeness

    # ======================================================================
    # 🔥🔥🔥 MAIN SCAN METHOD - WITH CORE WIRING FIX + ENRICHMENT + FINAL CALL FLOW
    # ======================================================================
    
    def scan(self, snapshot: Dict[str, Any] = None) -> Optional[Dict[str, Any]]:
        """
        MAIN SCAN METHOD - WITH CENTRAL CONTEXT WIRING FIX + ENRICHMENT + FINAL CALL FLOW
        
        🔥 FINAL CALL FLOW:
        1. Extract context
        2. Enrich with Chain Analysis (Layer 1)
        3. Enrich with Expiry Intelligence (Layer 2)
        4. Enrich with Market Edge (Layer 3)
        5. Calculate Data Completeness (Layer 4)
        6. 🔥 CENTRAL BRAIN PROCESS
        7. 🔥 MONEY BRAIN PROCESS
        8. 🔥 RISK ENGINE ADJUSTMENT
        9. Return FINAL TRADE DECISION
        """
        try:
            # ==============================================================
            # STEP 1: CONTEXT EXTRACTION
            # ==============================================================
            if snapshot is None:
                logger.warning("⚠️ No input received")
                return None
            
            ctx = snapshot if isinstance(snapshot, dict) else {}
            
            symbol = ctx.get("symbol", "UNKNOWN")
            spot = ctx.get("spot") or ctx.get("spot_price") or ctx.get("ltp") or 0
            chain_data = ctx.get("option_chain") or ctx.get("chain")
            expiry = ctx.get("expiry")
            
            if spot <= 0:
                logger.warning(f"⚠️ Invalid spot for {symbol}: {spot}")
                return None
            
            print(f"\n{'='*70}")
            print(f"🔍 SCAN START: {symbol} @ ₹{spot:,.2f}")
            print(f"{'='*70}")
            
            # ==============================================================
            # STEP 2: FETCH CHAIN DATA IF MISSING
            # ==============================================================
            if not chain_data and self.chain_fetcher:
                print(f"   🔄 Fetching option chain...")
                chain_response = self._fetch_ultra_fast_chain(symbol, spot)
                chain_data = chain_response.get("chain", [])
                expiry = chain_response.get("expiry", expiry)
                ctx["option_chain"] = chain_data
                ctx["chain"] = chain_data
                ctx["expiry"] = expiry
            
            # ==============================================================
            # 🔥 STEP 3: ENRICH WITH ALL INTELLIGENCE LAYERS
            # ==============================================================
            print(f"\n{'='*70}")
            print(f"🧠 ENRICHMENT LAYERS")
            print(f"{'='*70}")
            
            # Layer 1: Chain Analysis (Pattern Detection)
            ctx = self._enrich_with_chain_analysis(ctx)
            
            # Layer 2: Expiry Intelligence
            ctx = self._enrich_with_expiry_intelligence(ctx)
            
            # Layer 3: Market Edge
            ctx = self._enrich_with_market_edge(ctx)
            
            # Layer 4: Data Completeness
            ctx["data_completeness"] = self._calculate_data_completeness(ctx)
            
            # ==============================================================
            # 🔥 STEP 4: LAYER 0 - PSYCHOLOGY FIREWALL
            # ==============================================================
            filter_block = self._check_expiry_filter(ctx)
            if filter_block:
                return filter_block
            
            # ==============================================================
            # 🔥 STEP 5: CENTRAL BRAIN PROCESS
            # ==============================================================
            print(f"\n{'='*70}")
            print(f"🧠🔥 STEP 5: CENTRAL DECISION BRAIN (MASTER)")
            print(f"{'='*70}")
            
            # Prepare for remaining layers
            days_to_expiry = ctx.get("days_to_expiry", self._calculate_days_to_expiry(symbol, ctx))
            iv = ctx.get("iv", self._get_iv_level(ctx))
            volatility = ctx.get("volatility", self._get_intraday_volatility(ctx))
            trend_strength = ctx.get("trend_strength", self._get_trend_strength(ctx))
            asset_class = self._get_asset_class(symbol)
            instrument_type = ctx.get("instrument_type", "OPTION")
            
            # Build intelligence context for central brain
            intelligence_context = {
                "symbol": symbol,
                "spot": spot,
                "expiry": expiry,
                "days_to_expiry": days_to_expiry,
                "iv": iv,
                "volatility": volatility,
                "trend_strength": trend_strength,
                "option_chain": chain_data,
                "strike_map": ctx.get("strike_map"),
                "chain_analysis": ctx.get("chain_analysis"),
                "depth_analysis": ctx.get("depth_analysis"),
                "expiry_analysis": ctx.get("expiry_analysis"),
                "market_edge": ctx.get("market_edge"),
                "data_completeness": ctx.get("data_completeness"),
                "current_time": datetime.now().strftime("%H:%M"),
                "asset_class": asset_class,
                "instrument_type": instrument_type,
                "timestamp": datetime.now().isoformat()
            }
            
            central_decision = None
            if self.central_brain:
                try:
                    central_decision = self.central_brain.process(intelligence_context)
                    print(f"   ✅ Central Brain Output:")
                    print(f"      Decision: {central_decision.get('decision', 'UNKNOWN')}")
                    print(f"      Confidence: {central_decision.get('confidence', 0):.3f}")
                    print(f"      Direction: {central_decision.get('direction', 'NEUTRAL')}")
                except Exception as e:
                    print(f"   ⚠️ Central Brain error: {e}")
                    central_decision = {"decision": "NO_TRADE", "reason": f"Error: {e}"}
            else:
                print(f"   ⚠️ Central Brain not available")
                central_decision = {"decision": "WAIT", "reason": "Central Brain unavailable"}
            
            if central_decision.get("decision") == "NO_TRADE":
                print(f"\n🚫 CENTRAL BRAIN: NO_TRADE")
                return {
                    "status": "NO_TRADE",
                    "reason": "CENTRAL_BRAIN_BLOCK",
                    "central_decision": central_decision,
                    "symbol": symbol,
                    "spot": spot,
                    "timestamp": datetime.now().isoformat()
                }
            
            # ==============================================================
            # 🔥 STEP 6: MONEY BRAIN PROCESS
            # ==============================================================
            print(f"\n{'='*70}")
            print(f"💰 STEP 6: OPTIONS MONEY BRAIN (CORE EDGE)")
            print(f"{'='*70}")
            
            money_output = None
            if self.options_brain:
                try:
                    money_ctx = {
                        "symbol": symbol,
                        "spot": spot,
                        "option_chain": chain_data,
                        "expiry": expiry,
                        "days_to_expiry": days_to_expiry,
                        "iv": iv,
                        "volatility": volatility,
                        "chain_analysis": ctx.get("chain_analysis"),
                        "expiry_analysis": ctx.get("expiry_analysis"),
                        "market_edge": ctx.get("market_edge"),
                        "data_completeness": ctx.get("data_completeness"),
                        "central_decision": central_decision
                    }
                    
                    money_output = self.options_brain.analyze(symbol=symbol, spot=spot, context=money_ctx)
                    print(f"   ✅ Money Brain Output:")
                    print(f"      Hunt Mode: {money_output.get('hunt_mode', 'UNKNOWN')}")
                    print(f"      Edge Strength: {money_output.get('edge_strength', 0):.3f}")
                    print(f"      Probability: {money_output.get('probability', 0):.3f}")
                    print(f"      Recommended Strike: {money_output.get('recommended_strike', 0)} {money_output.get('recommended_type', 'CE')}")
                except Exception as e:
                    print(f"   ⚠️ Money Brain error: {e}")
                    money_output = {"hunt_mode": "WAIT", "edge_strength": 0.35}
            else:
                print(f"   ⚠️ Money Brain not available")
                money_output = {"hunt_mode": "WAIT", "edge_strength": 0.35}
            
            if money_output.get("hunt_mode") in ["WAIT", "BLOCK"]:
                print(f"\n⏸️ MONEY BRAIN: {money_output.get('hunt_mode')}")
                return {
                    "status": "NO_TRADE",
                    "reason": "MONEY_BRAIN_WAIT",
                    "money_output": money_output,
                    "central_decision": central_decision,
                    "symbol": symbol,
                    "spot": spot,
                    "timestamp": datetime.now().isoformat()
                }
            
            # ==============================================================
            # 🔥 STEP 7: RISK ENGINE ADJUSTMENT
            # ==============================================================
            print(f"\n{'='*70}")
            print(f"⚠️ STEP 7: BOSS RISK ENGINE (FINAL ADJUSTMENT)")
            print(f"{'='*70}")
            
            final_decision = None
            if self.risk_engine:
                try:
                    trade = {
                        "symbol": symbol,
                        "spot": spot,
                        "direction": central_decision.get("direction", "NEUTRAL"),
                        "strike": money_output.get("recommended_strike", 0),
                        "option_type": money_output.get("recommended_type", "CE"),
                        "entry_price": money_output.get("entry_price", spot),
                        "stop_loss": money_output.get("stop_loss", 0),
                        "target": money_output.get("target_price", 0),
                        "risk_reward": money_output.get("risk_reward", 0),
                        "edge_strength": money_output.get("edge_strength", 0.5),
                        "probability": money_output.get("probability", 0.5),
                        "days_to_expiry": days_to_expiry
                    }
                    
                    final_decision = self.risk_engine.adjust_trade(
                        decision=trade,
                        confidence=money_output.get("edge_strength", 0.5)
                    )
                    
                    print(f"   ✅ Risk Engine Output:")
                    print(f"      Approved: {final_decision.get('approved', False)}")
                    print(f"      Adjusted Edge: {final_decision.get('adjusted_edge', 0):.3f}")
                    print(f"      Risk Score: {final_decision.get('risk_score', 0):.1f}")
                    print(f"      Final Lots: {final_decision.get('final_lots', 1)}")
                except Exception as e:
                    print(f"   ⚠️ Risk Engine error: {e}")
                    final_decision = {"approved": True, "adjusted_edge": money_output.get("edge_strength", 0.5), "final_lots": 1}
            else:
                print(f"   ⚠️ Risk Engine not available - using Money Brain decision")
                final_decision = {"approved": True, "adjusted_edge": money_output.get("edge_strength", 0.5), "final_lots": 1}
            
            # ==============================================================
            # 🔥 STEP 8: FINAL DECISION
            # ==============================================================
            print(f"\n{'='*70}")
            print(f"🎯 FINAL TRADE DECISION")
            print(f"{'='*70}")
            
            if final_decision.get("approved", False):
                threshold = self.get_edge_threshold(asset_class, instrument_type, symbol)
                final_edge = final_decision.get("adjusted_edge", money_output.get("edge_strength", 0.5))
                
                if final_edge >= threshold:
                    print(f"✅✅✅ TRADE APPROVED!")
                    print(f"   Symbol: {symbol}")
                    print(f"   Strike: {money_output.get('recommended_strike', 0)} {money_output.get('recommended_type', 'CE')}")
                    print(f"   Entry: ₹{money_output.get('entry_price', spot):.2f}")
                    print(f"   SL: ₹{money_output.get('stop_loss', 0):.2f}")
                    print(f"   Target: ₹{money_output.get('target_price', 0):.2f}")
                    print(f"   Edge: {final_edge:.3f}")
                    print(f"   Probability: {money_output.get('probability', 0):.3f}")
                    print(f"   Lots: {final_decision.get('final_lots', 1)}")
                    
                    return {
                        "status": "ATTACK_APPROVED",
                        "trade": True,
                        "symbol": symbol,
                        "spot": spot,
                        "strike": money_output.get("recommended_strike", 0),
                        "option_type": money_output.get("recommended_type", "CE"),
                        "entry_price": money_output.get("entry_price", spot),
                        "stop_loss": money_output.get("stop_loss", 0),
                        "target": money_output.get("target_price", 0),
                        "risk_reward": money_output.get("risk_reward", 0),
                        "edge_strength": final_edge,
                        "probability": money_output.get("probability", 0),
                        "final_lots": final_decision.get("final_lots", 1),
                        "central_decision": central_decision,
                        "money_output": money_output,
                        "risk_decision": final_decision,
                        "data_completeness": ctx.get("data_completeness"),
                        "chain_analysis": ctx.get("chain_analysis"),
                        "expiry_analysis": ctx.get("expiry_analysis"),
                        "market_edge": ctx.get("market_edge"),
                        "timestamp": datetime.now().isoformat()
                    }
                else:
                    print(f"⚠️ Edge {final_edge:.3f} below threshold {threshold:.3f} - NO TRADE")
                    return {
                        "status": "NO_TRADE",
                        "reason": "EDGE_BELOW_THRESHOLD",
                        "edge": final_edge,
                        "threshold": threshold,
                        "symbol": symbol,
                        "spot": spot,
                        "timestamp": datetime.now().isoformat()
                    }
            else:
                print(f"🚫 TRADE REJECTED BY RISK ENGINE")
                return {
                    "status": "NO_TRADE",
                    "reason": "RISK_ENGINE_REJECT",
                    "risk_decision": final_decision,
                    "symbol": symbol,
                    "spot": spot,
                    "timestamp": datetime.now().isoformat()
                }
            
        except Exception as e:
            logger.error(f"❌ Scan error: {e}")
            import traceback
            traceback.print_exc()
            return None

    def process(self, snapshot: Dict[str, Any] = None) -> Optional[Dict[str, Any]]:
        """Process method - calls scan with central context support"""
        return self.scan(snapshot)
    
    def analyze(self, snapshot: Dict[str, Any] = None) -> Optional[Dict[str, Any]]:
        """Analyze method - calls scan with central context support"""
        return self.scan(snapshot)
    
    def update_context(self, new_context: Dict[str, Any]):
        self.config.update(new_context)
        if "regime" in new_context:
            self.current_regime = new_context["regime"]


def create_scan_engine(context: Dict[str, Any]) -> ScanEngine:
    """Factory function to create scan engine instance"""
    return ScanEngine(context)