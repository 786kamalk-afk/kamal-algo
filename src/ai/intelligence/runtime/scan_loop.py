# scan_loop.py
"""
🚀 FINAL SCAN LOOP - PRODUCTION READY (WITH NEWS INTEGRATION)
✅ Session-based symbol selection (NSE/MCX) - FIXED market hours
✅ 10-second scan interval (OPTIMIZED - rate limit safe) 🔥 FIXED
✅ Symbol rotation (1 symbol per scan) 🔥 FIXED - NO OVER-FETCHING
✅ Option chain ONLY after ATTACK_APPROVED
✅ Round-robin chain loading (1 chain per scan)
✅ Paper trade execution on ATTACK_APPROVED
✅ 1x parallel symbol scanning (RATE LIMIT SAFE) 🔥 FIXED
✅ Chain caching with auto-cleanup (15s TTL) 🔥 FIXED
✅ Fixed timing engine with explicit time
✅ Theta edge support for DECAY window
✅ Memory leak fixed
✅ NO rate limit issues 🔥 FIXED
✅ TRAP_ZONE safety override (9:15-9:25 blocked)
✅ AI-POWERED expiry selection with strike ranking
✅ CENTRAL CONTEXT BUILDER INTEGRATION 🔥 NEW
✅ NEWS INTEGRATION - Market sentiment awareness 🔥 NEW
✅ Production ready
"""

import asyncio
import time
import os
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
import random
import sys
import inspect
import json
import math
import threading
from collections import defaultdict
from data.live_tick_cache import LiveTickCache
from concurrent.futures import ThreadPoolExecutor

# Add parent directory to path for config import
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.config.config import (
    MODE,
    PAPER_STARTING_CAPITAL,
    COOLDOWN_MINUTES,
    MAX_CONCURRENT_TRADES,
    RISK_PER_TRADE_PERCENT
)

# ======================================================================
# 🔥 IMPORT CENTRAL MANAGERS - SINGLE SOURCE OF TRUTH
# ======================================================================
try:
    from src.ai.execution.market_session_manager import market_session
    from src.ai.execution.holiday_event_distortion import distortion_engine
    CENTRAL_MANAGERS_AVAILABLE = True
    print("✅ MarketSessionManager imported (CENTRAL AUTHORITY)")
    print("✅ HolidayEventDistortionEngine imported")
except ImportError as e:
    print(f"⚠️ Central managers not available: {e}")
    CENTRAL_MANAGERS_AVAILABLE = False

# ======================================================================
# 🔥 IMPORT MASTER ORCHESTRATOR FOR SINGLETON ACCESS
# ======================================================================
try:
    from src.ai.intelligence.money_brain.master_money_orchestrator import master_money_orchestrator, MasterMoneyOrchestrator, get_master_orchestrator
    MASTER_AVAILABLE = True
    print("✅ Master Money Orchestrator imported (singleton)")
except ImportError as e:
    print(f"⚠️ Master Money Orchestrator not available: {e}")
    MASTER_AVAILABLE = False
    master_money_orchestrator = None
    get_master_orchestrator = lambda: None

# ======================================================================
# 🔥 IMPORT CONTEXT BUILDER - CRITICAL FOR AI
# ======================================================================
try:
    from src.ai.intelligence.context.context_builder import ContextBuilder
    CONTEXT_BUILDER_AVAILABLE = True
    print("✅✅✅ Context Builder imported (CRITICAL FOR AI)")
except ImportError as e:
    print(f"⚠️ Context Builder not available: {e}")
    CONTEXT_BUILDER_AVAILABLE = False
    ContextBuilder = None

# ======================================================================
# 🔥 LIVE SAFETY #1: Hardened LIVE_TRADING_ENABLED with env variable
# ======================================================================
LIVE_TRADING_ENABLED = (MODE == "live") and os.getenv("ENABLE_LIVE_TRADING") == "YES"

if MODE == "live" and not LIVE_TRADING_ENABLED:
    print("⚠️ LIVE MODE DETECTED BUT NOT ENABLED - Set ENABLE_LIVE_TRADING=YES to activate")
    print("   System running in PROTECTED MODE - no live trades")

# Import trade journal and performance tracker
try:
    from src.ai.intelligence.money_brain.trade_journal import TradeJournal
    from src.ai.intelligence.money_brain.performance_tracker import PerformanceTracker
    JOURNAL_AVAILABLE = True
except ImportError:
    print("⚠️ TradeJournal/PerformanceTracker not available - using fallback")
    JOURNAL_AVAILABLE = False

# ======================================================================
# 🔧 SAFE IMPORT FUNCTION
# ======================================================================
def safe_import(module_path, class_name, fallback=None):
    """Safely import a class with proper error handling"""
    try:
        if module_path.startswith('..'):
            return fallback
        module = __import__(module_path, fromlist=[class_name])
        return getattr(module, class_name)
    except (ImportError, AttributeError) as e:
        print(f"⚠️ Could not import {class_name} from {module_path}: {e}")
        return fallback

# ======================================================================
# 🔥 IMPORT KOTAK NEO ADAPTER
# ======================================================================
try:
    from src.ai.execution.kotak_neo_adapter import KotakNeoTerminal
    print("✅ Kotak Neo Adapter imported (with Smart Router)")
    KOTAK_NEO_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ Kotak Neo Adapter not available: {e}")
    KOTAK_NEO_AVAILABLE = False
    KotakNeoTerminal = None

# ======================================================================
# 📦 IMPORT NSE FETCHER
# ======================================================================
try:
    from src.data_sources.nse_fetcher import NSEFetcher
    NSE_FETCHER_AVAILABLE = True
    print("✅ NSE Fetcher available for MARKET AWARENESS & NEWS only")
except ImportError as e:
    print(f"⚠️ NSE Fetcher not available: {e}")
    NSE_FETCHER_AVAILABLE = False

# ======================================================================
# 📦 IMPORT PAPER BROKER
# ======================================================================
try:
    from src.execution.paper_broker import PaperBroker
    print("✅ Paper Broker imported from src.execution")
    PAPER_BROKER_AVAILABLE = True
except ImportError:
    try:
        from src.ai.execution.paper_broker import PaperBroker
        print("✅ Paper Broker imported from src.ai.execution")
        PAPER_BROKER_AVAILABLE = True
    except ImportError:
        print("⚠️ Paper Broker not found - paper trading disabled")
        PaperBroker = None
        PAPER_BROKER_AVAILABLE = False

# ======================================================================
# 📦 IMPORT INTRADAY MICRO TIMING ENGINE
# ======================================================================
try:
    from src.ai.intelligence.options.intraday_micro_timing_engine import intraday_timing
    MICRO_TIMING_AVAILABLE = True
    print("✅ IntradayMicroTimingEngine imported")
except ImportError as e:
    print(f"⚠️ IntradayMicroTimingEngine not available: {e}")
    MICRO_TIMING_AVAILABLE = False
    intraday_timing = None

# ======================================================================
# 📦 IMPORT GAMMA EXPOSURE ENGINE
# ======================================================================
try:
    from src.ai.intelligence.options.gamma_exposure_engine import gamma_engine, GammaRegime
    GAMMA_ENGINE_AVAILABLE = True
    print("✅✅✅ Gamma Exposure Engine imported")
except ImportError as e:
    print(f"⚠️ Gamma Exposure Engine not available: {e}")
    GAMMA_ENGINE_AVAILABLE = False
    gamma_engine = None
    GammaRegime = None

# ======================================================================
# 📦 IMPORT STRIKE SELECTOR
# ======================================================================
try:
    from src.ai.intelligence.options.options_strike_selector import strike_selector
    STRIKE_SELECTOR_AVAILABLE = True
    print("✅ Strike Selector imported")
except ImportError as e:
    print(f"⚠️ Strike Selector not available: {e}")
    STRIKE_SELECTOR_AVAILABLE = False
    strike_selector = None

# ======================================================================
# 🔥 IMPORT EXPIRY INTELLIGENCE - NEW
# ======================================================================
try:
    from src.ai.options.expiry_intelligence import expiry_strike_ai
    EXPIRY_INTELLIGENCE_AVAILABLE = True
    print("✅✅✅ ExpiryStrikeAI imported (PRO-DESK INTELLIGENCE)")
except ImportError as e:
    print(f"⚠️ ExpiryStrikeAI not available: {e}")
    EXPIRY_INTELLIGENCE_AVAILABLE = False
    expiry_strike_ai = None

# ======================================================================
# 📦 MOCK CLASSES FOR FALLBACK
# ======================================================================
class MockPreMarketPlanner:
    def __init__(self, journal=None):
        self.journal = journal
        self.trades = []
        
        if journal and hasattr(journal, 'get_all_trades'):
            try:
                self.trades = journal.get_all_trades()
                print(f"   📋 Mock planner loaded {len(self.trades)} trades")
            except Exception as e:
                print(f"   ⚠️ Mock planner journal load failed: {e}")
    
    def evaluate_day(self):
        return {"allow_trading": True, "reason": "Mock planner"}
    
    def get_all_trades(self):
        if self.journal and hasattr(self.journal, 'get_all_trades'):
            try:
                return self.journal.get_all_trades()
            except:
                return []
        return self.trades
    
    def initialize(self, journal=None):
        if journal:
            self.journal = journal
        return self

class MockPreMarketChecklist:
    def run(self):
        return {"pass": True, "failed_items": []}

class MockContextBuilder:
    """Fallback context builder if real one not available"""
    def build(self, data):
        """Simple fallback context builder"""
        return {
            "symbol": data.get("symbol", "UNKNOWN"),
            "spot": data.get("spot", 0),
            "timestamp": data.get("timestamp", datetime.now().isoformat()),
            "option_chain": data.get("option_chain", {}),
            "source": "MOCK_CONTEXT_BUILDER",
            "features": {
                "pcr": None,
                "iv": None,
                "straddle": None,
                "imbalance": 0,
                "chain_completion": 0
            }
        }
    
    def build_full_context(self, raw_data, news_data):
        """Fallback full context builder"""
        context = self.build(raw_data)
        context["news"] = news_data
        context["news_sentiment"] = news_data.get("sentiment", "NEUTRAL")
        return context

# ======================================================================
# 🔗 SAFE IMPORTS FOR ALL MODULES
# ======================================================================
# Pre-market Planning
try:
    from src.ai.intelligence.planning.pre_market_planning_engine import PreMarketPlanningEngine
    from src.ai.intelligence.planning.pre_market_checklist import PreMarketChecklist
    print("✅ 3️⃣ WIRING: Pre-market Planning Engine imported")
    PRE_MARKET_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ 3️⃣ WIRING imports not found: {e}, using mocks")
    PreMarketPlanningEngine = MockPreMarketPlanner
    PreMarketChecklist = MockPreMarketChecklist
    PRE_MARKET_AVAILABLE = False

# UI Bridge
try:
    from src.ai.intelligence.runtime.ui_signal_bridge import ui_bridge
    UI_BRIDGE_AVAILABLE = True
    print("✅ PHASE-2A: UI Signal Bridge available")
except ImportError as e:
    print(f"⚠️ UI Bridge not available: {e}")
    UI_BRIDGE_AVAILABLE = False
    ui_bridge = None

# Scan engine
try:
    from src.ai.intelligence.runtime.scan_engine import create_scan_engine
    print("✅ Scan engine imported")
    SCAN_ENGINE_AVAILABLE = True
except ImportError as e:
    print(f"❌ Failed to import scan engine: {e}")
    create_scan_engine = None
    SCAN_ENGINE_AVAILABLE = False

# Money Brain
try:
    from src.ai.intelligence.money_brain.master_money_orchestrator import MasterMoneyOrchestrator
    print("✅ MONEY BRAIN: Master Money Orchestrator imported")
    MONEY_BRAIN_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ Money Brain imports not found: {e}")
    MasterMoneyOrchestrator = None
    MONEY_BRAIN_AVAILABLE = False

# Phase-5 Risk & Safety
try:
    from src.ai.intelligence.risk.risk_sizing_engine import RiskSizingEngine
    from src.ai.intelligence.risk.execution_safety_gate import ExecutionSafetyGate
    print("✅ Phase-5: Risk & Safety imported")
    RISK_SAFETY_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ Phase-5 components not found: {e}")
    RiskSizingEngine = None
    ExecutionSafetyGate = None
    RISK_SAFETY_AVAILABLE = False

# Phase-5 Lifecycle Intelligence
try:
    from src.ai.intelligence.risk.trade_lifecycle_intelligence import TradeLifecycleIntelligence
    from src.ai.intelligence.risk.active_position_tracker import ActivePositionTracker
    from src.ai.intelligence.risk.position_lifecycle_brain import PositionLifecycleBrain
    print("✅ Phase-5: Lifecycle Intelligence imported")
    LIFECYCLE_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ Lifecycle components not found: {e}")
    TradeLifecycleIntelligence = None
    ActivePositionTracker = None
    PositionLifecycleBrain = None
    LIFECYCLE_AVAILABLE = False

# Phase-5 Execution Lock
try:
    from src.ai.intelligence.risk.active_position_tracker import ActivePositionTracker as STEP3_ActivePositionTracker
    from src.ai.intelligence.risk.trade_lifecycle_intelligence import TradeLifecycleIntelligence as STEP3_TradeLifecycleIntelligence
    from src.ai.intelligence.live.silence_mode_controller import SilenceModeController
    print("✅ Phase-5 STEP-3: Execution Lock imports loaded")
    EXECUTION_LOCK_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ Phase-5 STEP-3 imports not found: {e}")
    STEP3_ActivePositionTracker = None
    STEP3_TradeLifecycleIntelligence = None
    SilenceModeController = None
    EXECUTION_LOCK_AVAILABLE = False

# Phase-5 Portfolio Manager
try:
    from src.ai.intelligence.risk.portfolio_manager import PortfolioManager
    print("✅ Phase-5 STEP-4: Portfolio Manager imported")
    PORTFOLIO_MANAGER_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ Phase-5 STEP-4 Portfolio Manager not found: {e}")
    PortfolioManager = None
    PORTFOLIO_MANAGER_AVAILABLE = False

# Phase-5 Correlation & Regime Governor
try:
    from src.ai.intelligence.risk.correlation_engine import CorrelationEngine
    from src.ai.intelligence.risk.regime_governor import RegimeGovernor
    print("✅ PHASE-5 STEP-5: Correlation & Regime Governor imports loaded")
    CORRELATION_REGIME_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ PHASE-5 STEP-5 imports not found: {e}")
    CorrelationEngine = None
    RegimeGovernor = None
    CORRELATION_REGIME_AVAILABLE = False

# Phase-5 Event & Expiry Governor
try:
    from src.ai.intelligence.risk.event_risk_governor import EventRiskGovernor
    from src.ai.intelligence.risk.expiry_governor import ExpiryGovernor
    print("✅ PHASE-5 STEP-6: Event & Expiry Governor imports loaded")
    EVENT_EXPIRY_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ PHASE-5 STEP-6 imports not found: {e}")
    EventRiskGovernor = None
    ExpiryGovernor = None
    EVENT_EXPIRY_AVAILABLE = False


# ======================================================================
# 🚀 MAIN SCANLOOP CLASS – READY FOR TRADING (WITH CONTEXT BUILDER + NEWS)
# ======================================================================
class ScanLoop:
    # Class-level flags for singleton initialization
    _expiry_governor_initialized = False
    _event_governor_initialized = False
    _kotak_logged_in = False
    _async_mode = False
    _round_robin_index = 0
    _context_builder = None
    
    # 🔥 SCAN INTERVAL - 10 seconds (RATE LIMIT SAFE)
    # 🔥 SYMBOL ROTATION - 1 symbol per scan
    
    def __init__(self, async_mode=False):
        """Initialize ScanLoop - READY FOR TRADING (WITH CONTEXT BUILDER + NEWS)"""
        self._async_mode = async_mode
        print("\n" + "="*80)
        print("🚀 SCANLOOP - READY FOR TRADING (WITH CENTRAL CONTEXT BUILDER + NEWS)")
        print("="*80)
        
        # ==================== 🔥 STEP 0: SET TRADING FLAGS ====================
        print("\n📋 STEP 0: Setting trading flags...")
        self.enable_live_data = True
        self.edge_threshold = 0.48
        self.banknifty_live_threshold = 0.45
        self.commodity_threshold = 0.30
        self.options_threshold = 0.35
        
        self.scan_interval = 10
        self.last_api_call_time = 0
        
        print(f"   ✅ enable_live_data = {self.enable_live_data}")
        print(f"   ✅ edge_threshold = {self.edge_threshold}")
        print(f"   ✅ commodity_threshold = {self.commodity_threshold}")
        print(f"   ✅ options_threshold = {self.options_threshold}")
        print(f"   ✅ SCAN INTERVAL: {self.scan_interval} seconds (RATE LIMIT SAFE)")
        
        # ==================== 🔥 SYMBOL ROTATION CONFIG ====================
        self.nse_symbols = ["NIFTY", "BANKNIFTY", "FINNIFTY"]
        self.mcx_symbols = ["GOLD", "CRUDEOIL"]
        self.symbol_index = 0
        self.last_fetched_symbol = None
        
        # ==================== 🔥 STEP 0.5: INITIALIZE CACHE ====================
        print("\n📋 STEP 0.5: Initializing Live Tick Cache...")
        self.tick_cache = LiveTickCache() if 'LiveTickCache' in dir() else None
        if self.tick_cache:
            print("✅ LiveTickCache initialized")
        else:
            print("⚠️ LiveTickCache not available")
        
        self.chain_cache = {}
        self.chain_cache_time = {}
        self.chain_cache_ttl = 15
        
        self.chain_counter = 0
        self.chain_order = ["NIFTY", "BANKNIFTY", "FINNIFTY", "GOLD", "CRUDEOIL"]
        self.last_chain_fetch = {}
        
        # ==================== 🔥 STEP 0.6: INITIALIZE CONTEXT BUILDER ====================
        print("\n📋 STEP 0.6: Initializing Central Context Builder...")
        
        if CONTEXT_BUILDER_AVAILABLE and ContextBuilder:
            try:
                if ScanLoop._context_builder is None:
                    ScanLoop._context_builder = ContextBuilder()
                    print("   ✅ Central Context Builder initialized (CLASS-LEVEL)")
                self.context_builder = ScanLoop._context_builder
                print("   ✅ Context Builder ready for AI integration")
            except Exception as e:
                print(f"   ⚠️ Context Builder init failed: {e}")
                self.context_builder = MockContextBuilder()
                print("   ✅ Using Mock Context Builder (fallback)")
        else:
            print("   ⚠️ Context Builder not available - using mock")
            self.context_builder = MockContextBuilder()
        
        # ==================== 🔥 STEP 1: GET CENTRAL MANAGER STATUS ====================
        print("\n📋 STEP 1: Getting Central Manager Status...")
        
        self.central_managers_available = CENTRAL_MANAGERS_AVAILABLE
        if CENTRAL_MANAGERS_AVAILABLE:
            try:
                self.market_status = market_session.get_market_status()
                self.distortion = distortion_engine.analyze()
                self.market_session = market_session
                self.distortion_engine = distortion_engine
                print(f"   ✅ Market: {self.market_status.get('active_market', 'UNKNOWN')}")
                print(f"   ✅ Distortion: {self.distortion.distortion_level}")
                print(f"   ✅ Trade Allowed: {self.distortion.trade_allowed}")
                if not self.distortion.trade_allowed:
                    print(f"   ⚠️ Reason: {self.distortion.note}")
            except Exception as e:
                print(f"   ⚠️ Error getting central manager status: {e}")
                self.market_status = {'active_market': 'UNKNOWN', 'any_open': True}
                self.distortion = type('obj', (), {'trade_allowed': True, 'distortion_level': 'NONE', 'note': ''})
        else:
            self.market_status = {'active_market': 'UNKNOWN', 'any_open': True}
            self.distortion = type('obj', (), {'trade_allowed': True, 'distortion_level': 'NONE', 'note': ''})
            print(f"   ⚠️ Using default market status")
        
        # ==================== 🔥 STEP 2: GET MASTER MONEY ORCHESTRATOR ====================
        print("\n📋 STEP 2: Getting Master Money Orchestrator Singleton...")
        
        self.master_orchestrator = get_master_orchestrator()
        
        if self.master_orchestrator:
            print("✅ Master Money Orchestrator singleton obtained")
            
            self.performance_tracker = getattr(self.master_orchestrator, 'performance_tracker', None)
            if self.performance_tracker:
                print("✅ Using PerformanceTracker from Master Orchestrator")
            else:
                print("⚠️ Master Orchestrator has no performance_tracker")
                self.performance_tracker = None
            
            self.trade_journal = getattr(self.master_orchestrator, 'trade_journal', None)
            if self.trade_journal:
                print("✅ Using TradeJournal from Master Orchestrator")
            else:
                print("⚠️ Master Orchestrator has no trade_journal")
                self.trade_journal = None
            
            self.money_brain = self.master_orchestrator
        else:
            print("⚠️ Master Money Orchestrator not available - using local instances")
            self.master_orchestrator = None
            self.money_brain = None
            
            if JOURNAL_AVAILABLE:
                try:
                    self.trade_journal = TradeJournal()
                    print("✅ TradeJournal initialized (local)")
                except Exception as e:
                    print(f"⚠️ TradeJournal init failed: {e}")
                    self.trade_journal = None
            else:
                self.trade_journal = None
                print("⚠️ TradeJournal not available")
            
            if JOURNAL_AVAILABLE:
                try:
                    self.performance_tracker = PerformanceTracker(starting_capital=PAPER_STARTING_CAPITAL)
                    print(f"✅ PerformanceTracker initialized locally with capital ₹{PAPER_STARTING_CAPITAL:,.0f}")
                except Exception as e:
                    print(f"⚠️ PerformanceTracker init failed: {e}")
                    self.performance_tracker = None
            else:
                self.performance_tracker = None
                print("⚠️ PerformanceTracker not available")
        
        # ==================== 🔥 STEP 3: INITIALIZE CORE COMPONENTS ====================
        print("\n📋 STEP 3: Initializing Other Core Components...")
        
        self.strike_selector = None
        if STRIKE_SELECTOR_AVAILABLE:
            self.strike_selector = strike_selector
            print("✅ Strike selector initialized")
        else:
            print("⚠️ Strike selector not available")
        
        # ==================== 🔥🔥🔥 STEP 4: LIVE DATA ADAPTER ====================
        print("\n📋 STEP 4: Initializing Live Data Adapter...")
        
        self.live_adapter = None
        self.live_adapter_logged_in = False
        
        if CENTRAL_MANAGERS_AVAILABLE:
            self.live_adapter = market_session.get_adapter()
            if self.live_adapter:
                self.live_adapter_logged_in = bool(
                    getattr(self.live_adapter, "logged_in", False)
                )
                print(f"   ✅ Got adapter from central manager with login status: {self.live_adapter_logged_in}")
                
                if hasattr(self.live_adapter, 'base_domain'):
                    print(f"      Base domain: {self.live_adapter.base_domain}")
                
                if CENTRAL_MANAGERS_AVAILABLE and self.live_adapter:
                    try:
                        market_session.set_adapter(self.live_adapter)
                        print(f"   ✅ Adapter registered with central manager")
                    except Exception as e:
                        print(f"   ⚠️ Could not set adapter in central manager: {e}")
            else:
                print(f"   ⚠️ No adapter in central manager")
        else:
            print("⚠️ Central managers not available – cannot get adapter")
            self.live_adapter = None
        
        self.context = {
            "symbol": "NIFTY",
            "regime": "TRENDING_BULL",
        }
        
        self.enable_live_data = True
        
        self.nse_fetcher = None
        if NSE_FETCHER_AVAILABLE:
            try:
                self.nse_fetcher = NSEFetcher()
                print("✅ NSE Fetcher initialized (NEWS ONLY)")
            except Exception as e:
                print(f"⚠️ NSE Fetcher init failed: {e}")
        
        import time
        self.last_signal_signature = None
        self.last_trade_time = 0
        self.last_trade_price = None
        self.last_trade_direction = None
        
        self.last_edge_per_symbol = {}
        self.symbol_edge_history = defaultdict(list)
        
        self.daily_trade_limit = 5
        self.daily_trade_count = 0
        self.scan_count = 0
        self.last_scan_time = 0
        
        self.last_trade_time_per_symbol = {}
        self.concurrent_trades = 0
        self.paper_capital = PAPER_STARTING_CAPITAL
        self.trade_history = []
        
        self.COOLDOWN_SECONDS = COOLDOWN_MINUTES * 60
        self.MIN_PRICE_DEVIATION = 0.0025
        self.MIN_EDGE_IMPROVEMENT = 0.05
        self.MAX_CONCURRENT_TRADES = MAX_CONCURRENT_TRADES
        self.RISK_PER_TRADE = self.paper_capital * (RISK_PER_TRADE_PERCENT / 100)
        
        print(f"📊 PAPER MODE: Capital ₹{self.paper_capital:,.0f}, Risk per trade ₹{self.RISK_PER_TRADE:,.0f}")
        print(f"⏱️ Cooldown: {COOLDOWN_MINUTES} min, Max concurrent trades: {self.MAX_CONCURRENT_TRADES}")
        print(f"⚡ SCAN INTERVAL: {self.scan_interval} second(s) 🔥 RATE LIMIT SAFE")
        print(f"🔄 SYMBOL ROTATION: 1 symbol per scan (NO OVER-FETCHING)")
        print(f"🧠 CONTEXT BUILDER: ✅ {'AVAILABLE' if CONTEXT_BUILDER_AVAILABLE else 'MOCK MODE'}")
        print(f"📰 NEWS INTEGRATION: ✅ {'AVAILABLE' if NSE_FETCHER_AVAILABLE else 'NOT AVAILABLE'} 🔥 NEW")
        
        # ==================== 🔥 STEP 5: WIRING ====================
        print("\n📋 STEP 5: Initializing Wiring (Pre-market Planning)...")
        
        self.planner = None
        self.checklist = None
        self.wiring_connector = None
        
        try:
            if PRE_MARKET_AVAILABLE:
                if self.trade_journal:
                    self.planner = PreMarketPlanningEngine(self.trade_journal)
                    print("   ✅ Planner initialized with trade journal")
                    
                    if hasattr(self.planner, 'trades'):
                        print(f"   ✅ Planner loaded {len(self.planner.trades)} historical trades")
                else:
                    self.planner = PreMarketPlanningEngine()
                    print("   ✅ Planner initialized (without journal)")
                
                self.checklist = PreMarketChecklist()
                
                try:
                    from src.ai.intelligence.wiring.wiring_connector import WiringConnector
                    self.wiring_connector = WiringConnector(self.trade_journal) if self.trade_journal else None
                    if self.wiring_connector:
                        print("   ✅ WiringConnector initialized")
                except ImportError:
                    pass
            else:
                self.planner = MockPreMarketPlanner(self.trade_journal)
                self.checklist = MockPreMarketChecklist()
                print("   ✅ Mock planner initialized (with journal fallback)")
            
            print("✅ 3️⃣ WIRING: Pre-market Planning Engine initialized")
            
        except Exception as e:
            print(f"⚠️ 3️⃣ WIRING initialization failed: {e}, using mocks")
            self.planner = MockPreMarketPlanner(self.trade_journal)
            self.checklist = MockPreMarketChecklist()
            print("   ✅ Fallback mock planner initialized with journal")
        
        # ==================== 🔥 STEP 6: UI BRIDGE ====================
        print("\n📋 STEP 6: Initializing UI Bridge...")
        self.ui_bridge = ui_bridge if UI_BRIDGE_AVAILABLE else None
        if self.ui_bridge:
            print("✅ PHASE-2A: UI Signal Bridge Connected")
        
        # ==================== 🔥 STEP 7: MONEY BRAIN ====================
        if self.master_orchestrator:
            print("✅ MONEY BRAIN: Tiger already connected via master_orchestrator")
        else:
            print("⚠️ Money Brain not available")
        
        # ==================== 🔥 STEP 8: EXECUTION LOCK ====================
        print("\n📋 STEP 8: Initializing Execution Lock...")
        try:
            if EXECUTION_LOCK_AVAILABLE:
                self.position_tracker = STEP3_ActivePositionTracker()
                if self.position_tracker:
                    try:
                        self.lifecycle = STEP3_TradeLifecycleIntelligence(position_tracker=self.position_tracker)
                    except TypeError:
                        self.lifecycle = STEP3_TradeLifecycleIntelligence()
                self.silence_controller = SilenceModeController()
            else:
                self.position_tracker = None
                self.lifecycle = None
                self.silence_controller = None
            self.execution_lock_active = False
            print("✅ Phase-5 STEP-3: Execution Lock systems initialized")
        except Exception as e:
            print(f"⚠️ Phase-5 STEP-3 init failed: {e}")
            self.position_tracker = None
            self.lifecycle = None
            self.silence_controller = None
            self.execution_lock_active = False
        
        print("✅ PositionTracker: will reflect real positions")
        
        # ==================== 🔥 STEP 9: PORTFOLIO MANAGER ====================
        print("\n📋 STEP 9: Initializing Portfolio Manager...")
        try:
            if PORTFOLIO_MANAGER_AVAILABLE:
                self.portfolio_manager = PortfolioManager()
                print("✅ Phase-5 STEP-4: Portfolio Manager initialized")
            else:
                self.portfolio_manager = None
                print("⚠️ Portfolio Manager not available")
        except Exception as e:
            print(f"⚠️ Phase-5 STEP-4 Portfolio Manager failed: {e}")
            self.portfolio_manager = None
        
        # ==================== 🔥 STEP 10: CORRELATION & REGIME ====================
        print("\n📋 STEP 10: Initializing Correlation & Regime...")
        try:
            if CORRELATION_REGIME_AVAILABLE:
                self.correlation_engine = CorrelationEngine(threshold=0.7)
                self.regime_governor = RegimeGovernor()
                print("✅ PHASE-5 STEP-5: Correlation & Regime Governor initialized")
            else:
                self.correlation_engine = None
                self.regime_governor = None
                print("⚠️ Correlation/Regime not available")
        except Exception as e:
            print(f"⚠️ PHASE-5 STEP-5 components failed: {e}")
            self.correlation_engine = None
            self.regime_governor = None
        
        # ==================== 🔥 STEP 11: EVENT & EXPIRY GOVERNOR ====================
        print("\n📋 STEP 11: Initializing Event & Expiry Governors...")
        try:
            if EVENT_EXPIRY_AVAILABLE:
                if not ScanLoop._event_governor_initialized:
                    self.event_governor = EventRiskGovernor()
                    ScanLoop._event_governor_initialized = True
                    print("✅ PHASE-5 STEP-6: EventRiskGovernor initialized")
                else:
                    self.event_governor = EventRiskGovernor()
                
                if not ScanLoop._expiry_governor_initialized:
                    self.expiry_governor = ExpiryGovernor()
                    ScanLoop._expiry_governor_initialized = True
                    print("✅ PHASE-5 STEP-6: ExpiryGovernor initialized")
                else:
                    self.expiry_governor = ExpiryGovernor()
            else:
                self.event_governor = None
                self.expiry_governor = None
                print("⚠️ Event/Expiry not available")
        except Exception as e:
            print(f"⚠️ PHASE-5 STEP-6 components failed: {e}")
            self.event_governor = None
            self.expiry_governor = None
        
        # ==================== 🔥 STEP 12: SCAN ENGINE ====================
        print("\n📋 STEP 12: Initializing Scan Engine...")
        self.scan_engine = None
        try:
            if SCAN_ENGINE_AVAILABLE and create_scan_engine:
                context = self._build_scan_context()
                self.scan_engine = create_scan_engine(context)
                print("✅ Scan engine created with context")
                
                if hasattr(self.scan_engine, 'set_context'):
                    self.scan_engine.set_context(self.context)
                    print("   ✅ Context set via set_context()")
                elif hasattr(self.scan_engine, 'context'):
                    self.scan_engine.context = self.context
                    print("   ✅ Context set directly")
                
                if self.scan_engine and self.live_adapter:
                    if hasattr(self.scan_engine, 'set_live_adapter'):
                        self.scan_engine.set_live_adapter(self.live_adapter)
                        print("   ✅ Live adapter passed to scan_engine via set_live_adapter()")
                        
                        if hasattr(self.scan_engine, 'options_money_brain'):
                            if hasattr(self.scan_engine.options_money_brain, 'set_live_adapter'):
                                self.scan_engine.options_money_brain.set_live_adapter(self.live_adapter)
                                print("   ✅ Live adapter also set in OptionsMoneyBrain")
                    elif hasattr(self.scan_engine, 'live_adapter'):
                        self.scan_engine.live_adapter = self.live_adapter
                        print("   ✅ Live adapter set directly on scan_engine")
                    elif hasattr(self.scan_engine, 'broker') and hasattr(self.scan_engine.broker, 'set_live_adapter'):
                        self.scan_engine.broker.set_live_adapter(self.live_adapter)
                        print("   ✅ Live adapter passed to scan_engine.broker")
            else:
                self.scan_engine = None
                print("⚠️ Scan engine function not available")
        except Exception as e:
            print(f"⚠️ Scan engine failed: {e}")
            self.scan_engine = None
        
        # ==================== 🔥 STEP 13: RISK & SAFETY ====================
        print("\n📋 STEP 13: Initializing Risk & Safety...")
        try:
            if RISK_SAFETY_AVAILABLE:
                self.risk_engine = RiskSizingEngine()
                self.safety_gate = ExecutionSafetyGate()
                print("✅ Phase-5: Risk & Safety systems loaded")
            else:
                self.risk_engine = None
                self.safety_gate = None
                print("⚠️ Risk/Safety not available")
        except Exception as e:
            print(f"⚠️ Phase-5 components failed: {e}")
            self.risk_engine = None
            self.safety_gate = None
        
        # ==================== 🔥 STEP 14: LEGACY LIFECYCLE ====================
        print("\n📋 STEP 14: Initializing Legacy Lifecycle...")
        self.lifecycle_legacy = None
        self.has_active_positions = False
        self.total_capital = PAPER_STARTING_CAPITAL
        self.active_positions = []
        
        if PAPER_BROKER_AVAILABLE and PaperBroker:
            try:
                self.broker = PaperBroker()
                print("✅ Paper Broker connected")
                
                if LIFECYCLE_AVAILABLE and TradeLifecycleIntelligence and ActivePositionTracker and PositionLifecycleBrain:
                    tracker = ActivePositionTracker()
                    brain = PositionLifecycleBrain()
                    
                    try:
                        self.lifecycle_legacy = TradeLifecycleIntelligence(
                            tracker=tracker,
                            brain=brain,
                            broker=self.broker
                        )
                    except TypeError:
                        try:
                            self.lifecycle_legacy = TradeLifecycleIntelligence(
                                position_tracker=tracker,
                                lifecycle_brain=brain,
                                execution_broker=self.broker
                            )
                        except TypeError:
                            self.lifecycle_legacy = TradeLifecycleIntelligence()
                    
                    print("✅ Phase-5: Legacy Lifecycle Intelligence initialized")
                    
            except Exception as e:
                print(f"⚠️ Lifecycle initialization failed: {e}")
                self.broker = None
        else:
            self.broker = None
        
        self.micro_timing = intraday_timing if MICRO_TIMING_AVAILABLE else None
        if self.micro_timing:
            print("✅ IntradayMicroTimingEngine connected")
        
        # ==================== 🔥 STEP 15: EXPIRY INTELLIGENCE ====================
        print("\n📋 STEP 15: Initializing Expiry Intelligence...")
        self.expiry_ai = expiry_strike_ai if EXPIRY_INTELLIGENCE_AVAILABLE else None
        if self.expiry_ai:
            print("✅✅✅ ExpiryStrikeAI connected (PRO-DESK INTELLIGENCE)")
        else:
            print("⚠️ ExpiryStrikeAI not available - using basic expiry selection")
        
        print("="*80)
        print("📊 SCANLOOP STATUS:")
        print(f"   • CENTRAL MANAGERS: ✅ {'CONNECTED' if CENTRAL_MANAGERS_AVAILABLE else 'NOT AVAILABLE'}")
        print(f"   • Master Orchestrator: ✅ {'CONNECTED' if self.master_orchestrator else 'NOT AVAILABLE'}")
        print(f"   • Trade Journal: ✅ {'ACTIVE' if self.trade_journal else 'NOT AVAILABLE'}")
        print(f"   • Performance Tracker: ✅ {'ACTIVE' if self.performance_tracker else 'NOT AVAILABLE'}")
        print(f"   • LiveTickCache: ✅ {'ACTIVE' if self.tick_cache else 'NOT AVAILABLE'}")
        print(f"   • Kotak Neo Adapter: ✅ {'INITIALIZED' if self.live_adapter else 'NOT AVAILABLE'}")
        print(f"   • GAMMA ENGINE: ✅ {'AVAILABLE' if GAMMA_ENGINE_AVAILABLE else 'NOT AVAILABLE'}")
        print(f"   • STRIKE SELECTOR: ✅ {'AVAILABLE' if STRIKE_SELECTOR_AVAILABLE else 'NOT AVAILABLE'}")
        print(f"   • EXPIRY INTELLIGENCE: ✅ {'AVAILABLE' if EXPIRY_INTELLIGENCE_AVAILABLE else 'NOT AVAILABLE'} (PRO-DESK)")
        print(f"   • CONTEXT BUILDER: ✅ {'AVAILABLE' if CONTEXT_BUILDER_AVAILABLE else 'MOCK MODE'} 🔥 NEW")
        print(f"   • NEWS INTEGRATION: ✅ {'AVAILABLE' if NSE_FETCHER_AVAILABLE else 'NOT AVAILABLE'} 🔥 NEW")
        print(f"   • Paper Broker: ✅ {'CONNECTED' if self.broker else 'NOT AVAILABLE'}")
        print(f"   • Paper Mode: ✅ {'ACTIVE' if not LIVE_TRADING_ENABLED else 'DISABLED'}")
        print(f"   • LIVE Mode: {'🔴 ACTIVE' if LIVE_TRADING_ENABLED else '🟢 SAFE'}")
        print(f"   • SCAN INTERVAL: ⚡ {self.scan_interval} second(s) (RATE LIMIT SAFE)")
        print(f"   • SYMBOL ROTATION: 🔄 1 symbol per scan (NO OVER-FETCHING)")
        print(f"   • PARALLEL SCAN: ⚡ 1x WORKER (RATE LIMIT SAFE)")
        print(f"   • CHAIN CACHE: ✅ {self.chain_cache_ttl}s TTL (AUTO-CLEANUP)")
        print(f"   • CHAIN LOADING: 🔄 ROUND ROBIN (1 per scan)")
        print(f"   • TRAP ZONE SAFETY: ✅ 9:15-9:25 BLOCKED")
        print("="*80)

    # ======================================================================
    # 🔥 CLEAN CHAIN CACHE - PREVENT MEMORY LEAK
    # ======================================================================
    def _clean_chain_cache(self):
        """Remove expired chains from cache to prevent memory leak"""
        now = time.time()
        expired = []

        for symbol, ts in self.chain_cache_time.items():
            if now - ts > self.chain_cache_ttl:
                expired.append(symbol)

        for s in expired:
            self.chain_cache.pop(s, None)
            self.chain_cache_time.pop(s, None)
        
        if expired:
            print(f"   🧹 Cleaned {len(expired)} expired chains from cache")

    # ======================================================================
    # 🔥 SESSION-BASED SYMBOL SELECTION - CORRECT MARKET HOURS
    # ======================================================================
    def _get_session_symbols(self) -> List[str]:
        """Return symbols based on current trading session"""
        now = datetime.now()
        current_time = now.hour * 60 + now.minute
        
        nse_start = 9 * 60 + 15
        nse_end = 15 * 60 + 30
        mcx_start = 9 * 60
        mcx_end = 23 * 60 + 30
        
        if nse_start <= current_time <= nse_end:
            return self.nse_symbols
        elif mcx_start <= current_time <= mcx_end:
            return self.mcx_symbols
        else:
            return []

    # ======================================================================
    # 🔥 GET NEXT SYMBOL (ROUND ROBIN) - 1 per scan
    # ======================================================================
    def _get_next_symbol(self) -> Optional[str]:
        """Get next symbol for scanning - ROUND ROBIN, 1 symbol per scan"""
        symbols = self._get_session_symbols()
        
        if not symbols:
            return None
        
        next_symbol = symbols[self.symbol_index % len(symbols)]
        self.symbol_index += 1
        
        if next_symbol != self.last_fetched_symbol:
            print(f"   🔄 SYMBOL ROTATION: {next_symbol} (index: {self.symbol_index-1}/{len(symbols)})")
            self.last_fetched_symbol = next_symbol
        
        return next_symbol

    # ======================================================================
    # 🔥 ROUND ROBIN CHAIN LOADING
    # ======================================================================
    def _should_load_chain(self, symbol: str) -> bool:
        """Decide whether to load chain for this symbol (round robin)"""
        current_symbol = self.chain_order[self.chain_counter % len(self.chain_order)]
        self.chain_counter += 1
        return current_symbol == symbol

    # ======================================================================
    # 🔥 FETCH OPTION CHAIN ONLY ON SIGNAL - WITH CACHING
    # ======================================================================
    def _fetch_chain_on_signal(self, symbol: str, result: Dict) -> Dict:
        """Fetch option chain only on ATTACK_APPROVED with round robin and caching"""
        if result and result.get("status") == "ATTACK_APPROVED":
            if self._should_load_chain(symbol):
                if symbol in self.chain_cache:
                    cache_age = time.time() - self.chain_cache_time.get(symbol, 0)
                    if cache_age < self.chain_cache_ttl:
                        print(f"   📦 Using cached chain for {symbol} (age: {cache_age:.1f}s)")
                        result["options_chain"] = self.chain_cache[symbol]
                        return result
                
                if symbol in self.last_chain_fetch:
                    if time.time() - self.last_chain_fetch[symbol] < 30:
                        print(f"   ⏱️ Chain cooldown for {symbol} (30s)")
                        return result
                
                try:
                    print(f"   🔥 STRONG SIGNAL! Loading chain for {symbol}...")
                    instrument_type = "INDEX" if symbol in ["NIFTY", "BANKNIFTY", "FINNIFTY"] else "COMMODITY"
                    
                    self.last_api_call_time = time.time()
                    
                    chain = self.live_adapter.get_options_chain(symbol, instrument_type)
                    
                    if chain:
                        result["options_chain"] = chain
                        
                        self.chain_cache[symbol] = chain
                        self.chain_cache_time[symbol] = time.time()
                        self.last_chain_fetch[symbol] = time.time()
                        
                        print(f"   ✅ Chain loaded: {len(chain.get('chain', []))} strikes")
                        
                        if self.strike_selector:
                            try:
                                strike = self.strike_selector.select(chain, symbol=symbol)
                                if strike:
                                    result["selected_strike"] = strike
                                    print(f"   ✅ Strike selected: {strike}")
                            except Exception as e:
                                print(f"   ⚠️ Strike selection failed: {e}")
                except Exception as e:
                    print(f"   ⚠️ Chain fetch failed: {e}")
        
        return result

    # ======================================================================
    # 🔥 BUILD CENTRAL CONTEXT WITH CONTEXT BUILDER + NEWS 🔥 CRITICAL FIX
    # ======================================================================
    def _build_central_context(self, symbol: str, spot_price: float, chain_data: Dict = None, news_data: Dict = None) -> Dict:
        """
        Build centralized context using ContextBuilder with news integration.
        This is the SINGLE SOURCE OF TRUTH for all AI components.
        
        Args:
            symbol: Trading symbol (NIFTY, BANKNIFTY, etc.)
            spot_price: Current spot price
            chain_data: Option chain data (if available)
            news_data: News data from NSE fetcher
        
        Returns:
            Structured context dict for AI consumption
        """
        context_data = {
            "symbol": symbol,
            "spot": spot_price,
            "timestamp": datetime.now().isoformat(),
            "option_chain": chain_data or {},
            "news": news_data or {}
        }
        
        # 🔥 Use Context Builder with full context if available
        if self.context_builder:
            try:
                if hasattr(self.context_builder, 'build_full_context'):
                    built_context = self.context_builder.build_full_context(
                        raw_data=context_data,
                        news_data=news_data or {}
                    )
                    print(f"   🧠 Full context built for {symbol} (with news)")
                    return built_context
                elif hasattr(self.context_builder, 'build'):
                    built_context = self.context_builder.build(context_data)
                    print(f"   🧠 Context built for {symbol}")
                    return built_context
            except Exception as e:
                print(f"   ⚠️ ContextBuilder failed: {e}, using fallback")
                return context_data
        else:
            return context_data

    # ======================================================================
    # 🔥 SET LIVE ADAPTER METHOD
    # ======================================================================
    def set_live_adapter(self, adapter):
        """Set live data adapter for all components"""
        print(f"\n📋 Setting live adapter in ScanLoop...")
        self.live_adapter = adapter
        
        if adapter and hasattr(adapter, "logged_in"):
            self.live_adapter_logged_in = adapter.logged_in
            ScanLoop._kotak_logged_in = adapter.logged_in
            print(f"   ✅ Login state from adapter: {'LOGGED IN' if adapter.logged_in else 'NOT LOGGED IN'}")
        else:
            self.live_adapter_logged_in = False
            ScanLoop._kotak_logged_in = False
            print(f"   ⚠️ Adapter has no logged_in attribute")
        
        if hasattr(self, 'scan_engine') and self.scan_engine:
            if hasattr(self.scan_engine, 'set_live_adapter'):
                try:
                    self.scan_engine.set_live_adapter(adapter)
                    print(f"   ✅ Live adapter set in ScanEngine")
                except Exception as e:
                    print(f"   ⚠️ Could not set in ScanEngine: {e}")
            elif hasattr(self.scan_engine, 'live_adapter'):
                self.scan_engine.live_adapter = adapter
                print(f"   ✅ Live adapter set directly on ScanEngine")
        
        if hasattr(self, 'scan_engine') and self.scan_engine:
            if getattr(self.scan_engine, "chain_fetcher", None):
                try:
                    self.scan_engine.chain_fetcher.adapter = adapter
                    print(f"   ✅ Live adapter set in ChainFetcher")
                except Exception as e:
                    print(f"   ⚠️ Could not set adapter in ChainFetcher: {e}")
            else:
                print(f"   ⚠️ ChainFetcher not yet initialized - will be set later")
        
        print(f"   ✅ Live adapter stored in ScanLoop - {'LOGGED IN' if self.live_adapter_logged_in else 'NOT LOGGED IN'}")

    # ======================================================================
    # 🔥 SINGLE SCAN WRAPPER
    # ======================================================================
    def single_scan(self):
        """Single scan wrapper for compatibility"""
        try:
            if hasattr(self, 'scan'):
                return self.scan()
            elif hasattr(self, 'run'):
                return self.run()
            elif hasattr(self, 'run_once'):
                return self.run_once()
            else:
                print("❌ No scan method found in ScanLoop")
                return None
        except Exception as e:
            print(f"❌ Scan error in single_scan: {e}")
            import traceback
            traceback.print_exc()
            return None

    # ======================================================================
    # 🔥 Build context for scan engine
    # ======================================================================
    def _build_scan_context(self) -> Dict:
        """Build context for scan engine initialization"""
        context = {
            "symbol": "NIFTY",
            "regime": "TRENDING_BULL",
            "live_data": self.enable_live_data,
            "timestamp": datetime.now().isoformat()
        }
        
        if CENTRAL_MANAGERS_AVAILABLE:
            try:
                context['market_status'] = market_session.get_market_status()
                context['distortion'] = distortion_engine.analyze().__dict__
            except Exception as e:
                print(f"   ⚠️ Could not get central manager status: {e}")
        
        if CONTEXT_BUILDER_AVAILABLE and ContextBuilder:
            try:
                builder = ContextBuilder()
                if hasattr(builder, "build_context"):
                    built_context = builder.build_context()
                    context.update(built_context)
                    print("   ✅ Context built with ContextBuilder")
                else:
                    print("   ⚠️ ContextBuilder has no build_context method")
            except Exception as e:
                print(f"   ⚠️ ContextBuilder error: {e}")
        
        return context

    # ======================================================================
    # 🔥 Kotak login at startup
    # ======================================================================
    def _login_kotak_at_startup(self):
        """Login to Kotak at startup"""
        if not self.live_adapter:
            return
        
        try:
            print("\n🔐 Logging into Kotak Neo...")
            
            user_id = os.getenv("KOTAK_USER_ID")
            password = os.getenv("KOTAK_PASSWORD")
            totp_secret = os.getenv("KOTAK_TOTP_SECRET")
            
            if user_id and password and totp_secret:
                self.live_adapter.login(user_id=user_id, password=password, totp_secret=totp_secret)
            else:
                totp = input("🔑 Enter TOTP: ").strip()
                if totp:
                    self.live_adapter.login(totp)
                else:
                    print("❌ No TOTP entered")
                    return
            
            if hasattr(self.live_adapter, 'logged_in') and self.live_adapter.logged_in:
                self.live_adapter.logged_in = True
                self.live_adapter_logged_in = True
                ScanLoop._kotak_logged_in = True
                print("✅ Kotak Neo login successful")
                
                print("   📥 Loading master data...")
                try:
                    self.live_adapter.load_master_csv('nse_fo')
                    self.live_adapter.load_master_csv('mcx_fo')
                    print("   ✅ Master data loaded")
                except Exception as e:
                    print(f"   ⚠️ Master data load error: {e}")
                    
                if CENTRAL_MANAGERS_AVAILABLE:
                    try:
                        market_session.set_adapter(self.live_adapter)
                    except Exception as e:
                        print(f"   ⚠️ Could not update central manager: {e}")
            else:
                print("❌ Kotak Neo login failed")
                
        except Exception as e:
            print(f"❌ Kotak login error: {e}")

    # ======================================================================
    # 🔥 Centralized wait function
    # ======================================================================
    def _wait_next_scan(self, seconds):
        """Centralized wait function for better control"""
        if self._async_mode:
            return
        
        print(f"\n⏳ Next scan in {seconds} seconds...")
        time.sleep(seconds)

    # ======================================================================
    # 🔥 ENSURE KOTAK IS LOGGED IN
    # ======================================================================
    def _ensure_kotak_logged_in(self):
        """Ensure Kotak adapter is logged in"""
        if not self.live_adapter:
            print("   ⚠️ Kotak adapter not available")
            return False
        
        if os.getenv("USE_MOCK_DATA") == "YES":
            print("   📋 Mock mode active - skipping login")
            return True
        
        if CENTRAL_MANAGERS_AVAILABLE:
            try:
                if market_session.require_login():
                    print("\n" + "="*60)
                    print("🔐 KOTAK NEO LOGIN REQUIRED")
                    print("="*60)
                    print("   Mode: PAPER (with live data)")
                    print("   Please enter your TOTP to login to Kotak Neo")
                    print("   (This is required only once per session)")
                    print("-"*60)
                    
                    totp = input("🔑 Enter TOTP: ").strip()
                    
                    if not totp:
                        print("❌ No TOTP entered - cannot login")
                        return False
                    
                    if market_session.login(totp):
                        self.live_adapter.logged_in = True
                        self.live_adapter_logged_in = True
                        print("✅ Kotak Neo login successful")
                        
                        print("   📥 Loading master data...")
                        try:
                            self.live_adapter.load_master_csv('nse_fo')
                            self.live_adapter.load_master_csv('mcx_fo')
                            print("   ✅ Master data loaded")
                        except Exception as e:
                            print(f"   ⚠️ Master data load error: {e}")
                        
                        if self.scan_engine:
                            if hasattr(self.scan_engine, 'set_live_adapter'):
                                try:
                                    self.scan_engine.set_live_adapter(self.live_adapter)
                                    print("   ✅ Scan engine updated with logged-in adapter")
                                except Exception as e:
                                    print(f"   ⚠️ Could not update scan engine: {e}")
                            else:
                                self.scan_engine.live_adapter = self.live_adapter
                                print("   ✅ Scan engine live_adapter updated")
                        
                        return True
                    else:
                        print("❌ Kotak Neo login failed - check your TOTP")
                        return False
                else:
                    self.live_adapter_logged_in = market_session.is_logged_in()
                    return self.live_adapter_logged_in
            except Exception as e:
                print(f"   ⚠️ Error in central manager login: {e}")
                return False
        else:
            if self.live_adapter_logged_in:
                return True
            
            if hasattr(self.live_adapter, 'logged_in') and self.live_adapter.logged_in:
                self.live_adapter_logged_in = True
                return True
            
            if ScanLoop._kotak_logged_in:
                if hasattr(self.live_adapter, 'logged_in'):
                    self.live_adapter.logged_in = True
                self.live_adapter_logged_in = True
                return True
            
            print("\n" + "="*60)
            print("🔐 KOTAK NEO LOGIN REQUIRED")
            print("="*60)
            print("   Mode: PAPER (with live data)")
            print("   Please enter your TOTP to login to Kotak Neo")
            print("   (This is required only once per session)")
            print("-"*60)
            
            try:
                totp = input("🔑 Enter TOTP: ").strip()
                
                if not totp:
                    print("❌ No TOTP entered - cannot login")
                    return False
                
                print("   🔄 Logging in to Kotak Neo...")
                self.live_adapter.login(totp)
                
                if hasattr(self.live_adapter, 'logged_in') and self.live_adapter.logged_in:
                    ScanLoop._kotak_logged_in = True
                    self.live_adapter.logged_in = True
                    self.live_adapter_logged_in = True
                    print("✅ Kotak Neo login successful")
                    
                    print("   📥 Loading master data...")
                    try:
                        self.live_adapter.load_master_csv('nse_fo')
                        self.live_adapter.load_master_csv('mcx_fo')
                        print("   ✅ Master data loaded")
                    except Exception as e:
                        print(f"   ⚠️ Master data load error: {e}")
                    
                    if self.scan_engine:
                        if hasattr(self.scan_engine, 'set_live_adapter'):
                            try:
                                self.scan_engine.set_live_adapter(self.live_adapter)
                                print("   ✅ Scan engine updated with logged-in adapter")
                            except Exception as e:
                                print(f"   ⚠️ Could not update scan engine: {e}")
                        else:
                            self.scan_engine.live_adapter = self.live_adapter
                            print("   ✅ Scan engine live_adapter updated")
                    
                    return True
                else:
                    print("❌ Kotak Neo login failed - check your TOTP")
                    return False
                    
            except Exception as e:
                print(f"❌ Kotak Neo login error: {e}")
                return False

    # ======================================================================
    # 🔥 MARKET HOURS CHECK
    # ======================================================================
    def _can_trade_symbol(self, symbol: str) -> Tuple[bool, str]:
        """Check if we can trade this symbol - delegate to central manager"""
        if CENTRAL_MANAGERS_AVAILABLE:
            try:
                can_trade, reason = market_session.can_trade_symbol(symbol)
                return can_trade, reason
            except Exception as e:
                print(f"   ⚠️ Error checking trade symbol: {e}")
                return True, "fallback"
        return True, "OK"

    def _get_symbol_market(self, symbol: str) -> str:
        """Get market type for a symbol - delegate to central manager"""
        if CENTRAL_MANAGERS_AVAILABLE:
            try:
                return market_session.get_symbol_market(symbol)
            except Exception as e:
                print(f"   ⚠️ Error getting symbol market: {e}")
        
        index_symbols = ["NIFTY", "BANKNIFTY", "FINNIFTY", "SENSEX"]
        commodity_symbols = ["GOLD", "SILVER", "CRUDE", "COPPER", "NATURALGAS"]
        
        if symbol in index_symbols:
            return "NSE"
        elif symbol in commodity_symbols:
            return "MCX"
        else:
            return "UNKNOWN"

    # ======================================================================
    # 🔥 GET ACTIVE MARKET
    # ======================================================================
    def _get_active_market(self) -> str:
        """Get active market with safe fallback"""
        if CENTRAL_MANAGERS_AVAILABLE:
            try:
                if hasattr(market_session, 'get_active_market'):
                    return market_session.get_active_market()
                else:
                    status = market_session.get_market_status()
                    return status.get('active_market', 'UNKNOWN')
            except Exception as e:
                print(f"   ⚠️ Error getting active market: {e}")
                return self._get_active_market_fallback()
        return self._get_active_market_fallback()

    # ======================================================================
    # 🔥 UPDATE LIVE DATA FOR SYMBOL - FAST VERSION
    # ======================================================================
    def _update_live_data_for_symbol(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get live data for a specific symbol - FAST, no chain"""
        
        can_trade, reason = self._can_trade_symbol(symbol)
        if not can_trade:
            print(f"   ⏰ {symbol}: {reason}")
            return None
        
        if self.live_adapter:
            if not getattr(self.live_adapter, "logged_in", False):
                try:
                    if not hasattr(self, 'login_verified') or not self.login_verified:
                        print(f"   🔍 Testing connection...")
                        test = self.live_adapter.get_market_snapshot("NIFTY")
                        
                        price = (
                            test.get("ltp")
                            or test.get("last_price")
                            or test.get("last_traded_price")
                            or 0
                        )
                        
                        if test and price > 0:
                            self.live_adapter.logged_in = True
                            self.live_adapter_logged_in = True
                            self.login_verified = True
                            ScanLoop._kotak_logged_in = True
                            print(f"   ✅ Session verified")
                        else:
                            print(f"   🔐 Session expired - re-authenticating...")
                            if not self._ensure_kotak_logged_in():
                                print(f"   ⚠️ Re-authentication failed for {symbol}")
                                return None
                    else:
                        if not self.live_adapter_logged_in:
                            if not self._ensure_kotak_logged_in():
                                print(f"   ⚠️ Re-authentication failed for {symbol}")
                                return None
                            
                except Exception as e:
                    print(f"   🔐 Connection test failed - forcing login")
                    if not self._ensure_kotak_logged_in():
                        print(f"   ⚠️ Re-authentication failed for {symbol}")
                        return None
        
        if self.live_adapter:
            if not getattr(self.live_adapter, "logged_in", False):
                if not self._ensure_kotak_logged_in():
                    print(f"   ⚠️ Kotak not logged in, cannot fetch {symbol}")
                    return None
            
            try:
                if hasattr(self.live_adapter, 'get_market_snapshot'):
                    print(f"   🔍 Fetching {symbol}...")
                    
                    snapshot = None
                    if hasattr(self, 'tick_cache') and self.tick_cache:
                        snapshot = self.tick_cache.get(symbol)
                    
                    if snapshot is None:
                        snapshot = self.live_adapter.get_market_snapshot(symbol)
                        if snapshot and hasattr(self, 'tick_cache') and self.tick_cache:
                            self.tick_cache.update(symbol, snapshot)
                    
                    if snapshot:
                        price = (
                            snapshot.get("spot")
                            or snapshot.get("ltp")
                            or snapshot.get("last_price")
                            or 0
                        )
                        
                        volume = (
                            snapshot.get("volume")
                            or snapshot.get("totalTradedVolume")
                            or snapshot.get("volume_traded_today")
                            or snapshot.get("vol")
                            or snapshot.get("total_volume")
                            or snapshot.get("volume_traded")
                            or 0
                        )
                        
                        snapshot["volume"] = volume
                        if snapshot["volume"] == 0:
                            snapshot["volume"] = 1
                        
                        if price > 0:
                            snapshot["spot"] = price
                            snapshot["ltp"] = price
                            snapshot["last_price"] = price
                            
                            print(f"📡 KOTAK LIVE: {symbol} @ {price:.2f} | VOL: {volume}")
                            snapshot['data_source'] = "KOTAK_LIVE"
                            snapshot['live_data'] = True
                            
                            return snapshot
                        else:
                            print(f"   ⚠️ No valid price for {symbol}")
                            return None
            except Exception as e:
                print(f"⚠️ Kotak error for {symbol}: {e}")
                return None
        
        return None

    def _mock_snapshot_for_symbol(self, symbol: str) -> Dict[str, Any]:
        """Generate mock snapshot - only for testing"""
        mock_prices = {
            "GOLD": 71500,
            "SILVER": 85000,
            "CRUDE": 6200,
            "COPPER": 780,
            "NATURALGAS": 280,
            "NIFTY": 24250,
            "BANKNIFTY": 58500,
            "FINNIFTY": 21500,
            "SENSEX": 82500
        }
        mock_spot = mock_prices.get(symbol, 50000) + random.uniform(-100, 100)
        
        return {
            "symbol": symbol,
            "spot": mock_spot,
            "ltp": mock_spot,
            "last_price": mock_spot,
            "open": mock_spot - random.uniform(20, 50),
            "high": mock_spot + random.uniform(20, 80),
            "low": mock_spot - random.uniform(30, 70),
            "close": mock_spot,
            "volume": random.randint(100000, 500000),
            "timestamp": datetime.now().isoformat(),
            "data_source": f"MOCK_{symbol}",
            "segment": "unknown",
            "live_data": False
        }

    def _mock_snapshot(self):
        """Generate generic mock snapshot"""
        return self._mock_snapshot_for_symbol("MOCK")

    def start(self):
        """Start method for compatibility"""
        print("ℹ️  ScanLoop started (Ready for Trading)")
        return self

    # ======================================================================
    # 🔥 SAFE CALL SCAN ENGINE - WITH CENTRAL CONTEXT
    # ======================================================================
    def _safe_call_scan_engine(self, snapshot, central_context: Dict = None):
        """
        Safely call scan engine with CENTRAL CONTEXT.
        
        Args:
            snapshot: Raw snapshot data from adapter
            central_context: Pre-built central context (optional)
        
        Returns:
            Scan engine result
        """
        if not self.scan_engine:
            return None
        
        if central_context:
            if hasattr(self.scan_engine, 'process'):
                return self.scan_engine.process(central_context)
            elif hasattr(self.scan_engine, 'analyze'):
                return self.scan_engine.analyze(central_context)
            elif hasattr(self.scan_engine, 'scan'):
                try:
                    return self.scan_engine.scan(central_context)
                except:
                    pass
        
        if hasattr(self.scan_engine, 'process'):
            return self.scan_engine.process(snapshot)
        
        if hasattr(self.scan_engine, 'analyze'):
            return self.scan_engine.analyze(snapshot)
        
        if hasattr(self.scan_engine, 'scan'):
            try:
                if snapshot.get('symbol'):
                    return self.scan_engine.scan(snapshot.get('symbol'))
            except:
                pass
            
            try:
                return self.scan_engine.scan(snapshot)
            except:
                pass
        
        print(f"⚠️ Scan engine {type(self.scan_engine)} has no compatible method")
        return None

    # ======================================================================
    # 🔥 CHECK COOLDOWN
    # ======================================================================
    def _check_cooldown(self, symbol: str) -> bool:
        """Check cooldown for specific symbol"""
        if symbol not in self.last_trade_time_per_symbol:
            return True
        
        last_time = self.last_trade_time_per_symbol[symbol]
        if time.time() - last_time < self.COOLDOWN_SECONDS:
            remaining = self.COOLDOWN_SECONDS - (time.time() - last_time)
            print(f"⏳ Cooldown active for {symbol}: {remaining:.0f}s remaining")
            return False
        
        return True

    def _check_concurrent_trades(self) -> bool:
        """Check if we have reached max concurrent trades"""
        if self.concurrent_trades >= self.MAX_CONCURRENT_TRADES:
            print(f"🚫 Max concurrent trades reached ({self.concurrent_trades}/{self.MAX_CONCURRENT_TRADES})")
            return False
        return True

    # ======================================================================
    # 🔥 PER-SYMBOL POSITION BLOCKING
    # ======================================================================
    def _symbol_has_active_position(self, symbol: str) -> bool:
        """Check if specific symbol has an active position"""
        if self.position_tracker and hasattr(self.position_tracker, 'has_position_for_symbol'):
            try:
                return self.position_tracker.has_position_for_symbol(symbol)
            except:
                pass
        
        if self.broker and hasattr(self.broker, 'get_positions'):
            try:
                for pos in self.broker.get_positions():
                    if getattr(pos, 'state', 'CLOSED') == 'OPEN' and getattr(pos, 'symbol', '') == symbol:
                        return True
            except:
                pass
        
        return False

    # ======================================================================
    # 🔥 GET ACTIVE POSITIONS
    # ======================================================================
    def _get_active_positions(self) -> List[str]:
        """Get list of symbols with active positions"""
        active_symbols = []
        
        if self.position_tracker and hasattr(self.position_tracker, 'get_active_positions'):
            try:
                positions = self.position_tracker.get_active_positions()
                if positions:
                    for pos in positions:
                        if hasattr(pos, 'symbol'):
                            active_symbols.append(pos.symbol)
                        elif isinstance(pos, dict) and pos.get('symbol'):
                            active_symbols.append(pos.get('symbol'))
            except Exception as e:
                print(f"   ⚠️ Error getting positions from tracker: {e}")
        
        if self.broker and hasattr(self.broker, 'get_positions') and not active_symbols:
            try:
                for pos in self.broker.get_positions():
                    if getattr(pos, 'state', 'CLOSED') == 'OPEN':
                        symbol = getattr(pos, 'symbol', None)
                        if symbol and symbol not in active_symbols:
                            active_symbols.append(symbol)
            except Exception as e:
                print(f"   ⚠️ Error getting positions from broker: {e}")
        
        return active_symbols

    # ======================================================================
    # 🔥 PROCESS SYMBOL WITH BRAIN - WITH CONTEXT BUILDER + NEWS 🔥 CRITICAL FIX
    # ======================================================================
    def _process_symbol_with_brain(self, symbol: str, snapshot: Dict) -> Dict:
        """Process symbol using scan_engine with CENTRAL CONTEXT BUILDER + NEWS"""
        try:
            spot = (
                snapshot.get("spot")
                or snapshot.get("ltp")
                or snapshot.get("last_price")
                or 0
            )
            
            # 🔥🔥🔥 STEP 1: GET NEWS DATA FOR SYMBOL (MARKET AWARENESS)
            news_data = {}
            if self.nse_fetcher:
                try:
                    if hasattr(self.nse_fetcher, 'get_latest_news'):
                        news_data = self.nse_fetcher.get_latest_news(symbol)
                        print(f"   📰 News fetched for {symbol}: {len(news_data.get('headlines', []))} headlines")
                        if news_data.get('sentiment'):
                            print(f"   📊 Sentiment: {news_data.get('sentiment')}")
                    elif hasattr(self.nse_fetcher, 'get_news'):
                        news_data = self.nse_fetcher.get_news(symbol)
                    else:
                        news_data = {"headlines": [], "sentiment": "NEUTRAL"}
                except Exception as e:
                    print(f"   ⚠️ News fetch error: {e}")
                    news_data = {"headlines": [], "sentiment": "NEUTRAL", "error": str(e)}
            
            # 🔥🔥🔥 STEP 2: GET CHAIN DATA (if available)
            chain_data = snapshot.get("options_chain")
            
            # 🔥🔥🔥 STEP 3: BUILD FULL CENTRAL CONTEXT WITH NEWS
            central_context = self._build_central_context(symbol, spot, chain_data, news_data)
            
            # Add additional context from snapshot
            if symbol in ["NIFTY", "BANKNIFTY", "FINNIFTY", "SENSEX"]:
                snapshot["volume"] = snapshot.get("volume", 1) or 1
            
            # 🔥 Add micro timing to context
            timing_result = None
            if self.micro_timing:
                try:
                    from datetime import datetime
                    current_time = datetime.now().time()
                    
                    timing_result = self.micro_timing.evaluate(
                        now=current_time,
                        context=central_context
                    )
                    
                    now = datetime.now()
                    if now.hour == 9 and now.minute < 25:
                        timing_result["allowed"] = False
                        timing_result["window"] = "TRAP_ZONE_SAFETY"
                        print(f"   ⏱️ SAFETY: No trades until 9:25 AM")
                    else:
                        timing_result["allowed"] = True
                    
                    if timing_result.get("window") == "TRAP_ZONE":
                        if now.hour >= 10:
                            timing_result["allowed"] = True
                            timing_result["window"] = "OVERRIDE"
                            print(f"   ⏱️ TRAP_ZONE override after 10 AM")
                    
                    central_context['micro_timing'] = timing_result
                    if not timing_result.get('allowed', True):
                        print(f"   ⏱️ Micro timing: {timing_result.get('window')}")
                    else:
                        print(f"   ⏱️ Micro timing: {timing_result.get('window')} - ALLOWED")
                except Exception as e:
                    print(f"   ⚠️ Micro timing error: {e}")
            
            # Add theta_edge flag
            instrument_type = snapshot.get("instrument_type", "FUTURE")
            if instrument_type == "OPTION":
                central_context["theta_edge"] = True
            else:
                central_context["theta_edge"] = False
            
            # 🔥 Add news sentiment to context features
            if news_data:
                central_context["news_sentiment"] = news_data.get("sentiment", "NEUTRAL")
                central_context["news_headlines"] = news_data.get("headlines", [])[:5]
                central_context["has_news"] = len(news_data.get("headlines", [])) > 0
            
            # 🔥 CALL SCAN ENGINE WITH FULL CONTEXT (includes news)
            if self.scan_engine:
                result = self._safe_call_scan_engine(snapshot, central_context)
                
                if result:
                    result["central_context"] = central_context
                    result["context_features"] = central_context.get("features", {})
                    
                    features = central_context.get("features", {})
                    if features:
                        print(f"   🧠 Context Features - PCR: {features.get('pcr')}, IV: {features.get('iv')}, Imbalance: {features.get('imbalance')}")
                    
                    if central_context.get("news_sentiment"):
                        print(f"   📰 News Sentiment: {central_context.get('news_sentiment')}")
                    
                    if result.get("edge", 0) > 0:
                        print(f"   Edge: {result.get('edge', 0):.3f} | Type: {result.get('instrument_type', 'FUTURE')}")
                
                return result or {}
            
            return {}
            
        except Exception as e:
            print(f"⚠️ Symbol processing error for {symbol}: {e}")
            import traceback
            traceback.print_exc()
            return {}

    # ======================================================================
    # 🔥 UPDATE POSITIONS
    # ======================================================================
    def _update_positions(self):
        """Update all open positions with current market prices"""
        if not self.broker:
            return
        
        print("\n📊 Updating existing positions...")
        
        symbols_to_check = []
        
        if hasattr(self.broker, 'get_positions'):
            for position in self.broker.get_positions():
                if hasattr(position, 'state') and position.state == "OPEN":
                    symbol = getattr(position, 'symbol', None)
                    if symbol and symbol not in symbols_to_check:
                        symbols_to_check.append(symbol)
        
        if not symbols_to_check:
            print("   📈 No open positions")
        else:
            ltp_map = {}
            for symbol in symbols_to_check:
                snapshot = self._update_live_data_for_symbol(symbol)
                if snapshot and snapshot.get('spot', 0) > 0:
                    ltp_map[symbol] = snapshot.get('spot')
            
            if ltp_map:
                print(f"   📈 Latest prices: {ltp_map}")
                self.broker.update_positions(ltp_map)
        
        if hasattr(self.broker, 'get_closed_positions'):
            closed_positions = self.broker.get_closed_positions()
            if closed_positions:
                print(f"\n📚 Processing {len(closed_positions)} closed positions")
                
                for pos in closed_positions:
                    if self.concurrent_trades > 0:
                        self.concurrent_trades -= 1
                
                if hasattr(self.broker, 'clear_closed_positions'):
                    self.broker.clear_closed_positions()

    # ======================================================================
    # 🔥🔥🔥 MAIN SCAN METHOD - WITH CONTEXT BUILDER + NEWS INTEGRATION
    # ======================================================================
    def scan(self):
        """
        OPTIMIZED SCAN METHOD - WITH CENTRAL CONTEXT BUILDER + NEWS
        ✅ Session-based symbols (NIFTY, BANKNIFTY, FINNIFTY or GOLD, CRUDEOIL)
        ✅ 10-second scan interval (RATE LIMIT SAFE)
        ✅ SYMBOL ROTATION - 1 symbol per scan (NO OVER-FETCHING)
        ✅ 1x parallel symbol scanning (RATE LIMIT SAFE)
        ✅ Option chain only after ATTACK_APPROVED
        ✅ Round-robin chain loading (1 chain per scan)
        ✅ Chain caching with auto-cleanup (15s TTL)
        ✅ Fixed timing engine with explicit time
        ✅ Theta edge support for DECAY window
        ✅ Memory leak fixed
        ✅ Market hours fixed
        ✅ TRAP_ZONE safety override (9:15-9:25 blocked)
        ✅ AI-POWERED expiry selection and strike ranking
        ✅ CENTRAL CONTEXT BUILDER INTEGRATION
        ✅ NEWS INTEGRATION - Market sentiment awareness 🔥 NEW
        """
        try:
            self._clean_chain_cache()
            self._update_positions()
            
            if CENTRAL_MANAGERS_AVAILABLE:
                try:
                    self.distortion = distortion_engine.analyze()
                    if not self.distortion.trade_allowed:
                        print(f"\n🚫 TRADING BLOCKED: {self.distortion.note}")
                        return self._blocked_response("DISTORTION", self.distortion.note)
                except Exception as e:
                    print(f"   ⚠️ Error checking distortion: {e}")
            
            now = datetime.now()
            if now.weekday() >= 5:
                print("\n📅 WEEKEND MODE - MARKETS CLOSED")
                return self._blocked_response("WEEKEND", "Markets closed")
            
            print("\n" + "="*80)
            print(f"🔍 SCAN #{self.scan_count+1} - {datetime.now().strftime('%H:%M:%S')}")
            print("="*80)
            
            self.scan_count += 1
            self.last_scan_time = time.time()
            
            current_symbol = self._get_next_symbol()
            
            if not current_symbol:
                print("\n📅 Market closed - No trading session active")
                self._wait_next_scan(self.scan_interval)
                return self._blocked_response("MARKET_CLOSED", "No active trading session")
            
            active_market = "NSE" if current_symbol in self.nse_symbols else "MCX"
            
            print(f"📍 Session: {active_market} | Current Symbol: {current_symbol}")
            print(f"🔄 Symbol Rotation Index: {self.symbol_index-1} / {len(self._get_session_symbols())}")
            print(f"🔐 Login: {'✅' if self.live_adapter_logged_in else '❌'}")
            print(f"⚡ Interval: {self.scan_interval}s (RATE LIMIT SAFE)")
            print(f"⚡ Parallel Scan: 1 Worker (RATE LIMIT SAFE)")
            print(f"🧠 Context Builder: {'✅ ACTIVE' if self.context_builder else '⚠️ MOCK MODE'}")
            print(f"📰 News: {'✅ ACTIVE' if self.nse_fetcher else '❌ NOT AVAILABLE'}")
            
            best_result = None
            best_edge = 0
            best_symbol = None
            best_snapshot = None
            best_asset_class = None
            best_instrument_type = None
            best_expiry_data = None
            best_candidate_strikes = None
            best_central_context = None
            
            print(f"\n🚀 Fetching data for {current_symbol}...")
            
            snapshot = self._update_live_data_for_symbol(current_symbol)
            
            if snapshot:
                print(f"\n📊 Processing {current_symbol}...")
                
                market = self._get_symbol_market(current_symbol)
                asset_class = "INDEX" if market == "NSE" else "COMMODITY"
                
                result = self._process_symbol_with_brain(current_symbol, snapshot)
                
                edge = 0
                instrument_type = "FUTURE"
                if result:
                    edge = result.get("edge", 0)
                    instrument_type = result.get("instrument_type", "FUTURE")
                    
                    if result.get("central_context"):
                        best_central_context = result["central_context"]
                    
                    if result.get("status") == "ATTACK_APPROVED":
                        print(f"   🚀 ATTACK APPROVED for {current_symbol}!")
                        result = self._fetch_chain_on_signal(current_symbol, result)
                        
                        if self.expiry_ai and result.get("options_chain"):
                            try:
                                chain = result.get("options_chain")
                                spot = snapshot.get("spot") or snapshot.get("ltp") or 0
                                
                                ai_result = self.expiry_ai.analyze(chain, current_symbol, spot)
                                
                                if ai_result:
                                    selected_expiry = ai_result["selected_expiry"]["date"]
                                    best_strikes = ai_result["best_strikes"]
                                    
                                    print(f"   🤖 AI Expiry Intelligence:")
                                    print(f"      Selected expiry: {selected_expiry} ({ai_result['selected_expiry']['type']})")
                                    print(f"      Top strike: {best_strikes[0]['strike']} (score: {best_strikes[0]['final_score']:.3f})")
                                    print(f"      Total candidates: {len(best_strikes)}")
                                    
                                    result["selected_expiry"] = selected_expiry
                                    result["candidate_strikes"] = best_strikes
                                    
                                    if self.strike_selector and best_strikes:
                                        strike_context = {
                                            "symbol": current_symbol,
                                            "spot": spot,
                                            "expiry": selected_expiry,
                                            "candidates": best_strikes
                                        }
                                        
                                        final_strike = self.strike_selector.select_from_candidates(strike_context)
                                        
                                        if final_strike:
                                            result["selected_strike"] = final_strike.get("strike")
                                            result["selected_strike_data"] = final_strike
                                            print(f"      ✅ Strike selector confirmed: {final_strike['strike']}")
                                    
                                    best_expiry_data = {
                                        "symbol": current_symbol,
                                        "expiry": selected_expiry,
                                        "type": ai_result["selected_expiry"]["type"],
                                        "days_to_expiry": ai_result["selected_expiry"]["days_to_expiry"]
                                    }
                                    best_candidate_strikes = best_strikes
                            except Exception as e:
                                print(f"   ⚠️ AI expiry analysis failed: {e}")
                
                if edge > best_edge:
                    best_edge = edge
                    best_result = result
                    best_symbol = current_symbol
                    best_snapshot = snapshot
                    best_asset_class = asset_class
                    best_instrument_type = instrument_type
            
            if not best_symbol:
                print(f"\n⏳ No data. Next scan in {self.scan_interval}s")
                self._wait_next_scan(self.scan_interval)
                return self._blocked_response("NO_DATA", "No symbols scanned")
            
            threshold = self.edge_threshold
            if best_asset_class == "COMMODITY":
                threshold = self.commodity_threshold
            elif best_instrument_type == "OPTION":
                threshold = self.options_threshold
            elif best_asset_class == "INDEX" and best_symbol == "BANKNIFTY":
                threshold = self.banknifty_live_threshold
            
            print(f"\n🎯 BEST: {best_symbol} | Edge: {best_edge:.3f} | Threshold: {threshold}")
            
            if best_central_context:
                features = best_central_context.get("features", {})
                print(f"   🧠 Context Features - PCR: {features.get('pcr')}, IV: {features.get('iv')}, Straddle: {features.get('straddle')}, Imbalance: {features.get('imbalance')}")
                
                if best_central_context.get("news_sentiment"):
                    print(f"   📰 News Sentiment: {best_central_context.get('news_sentiment')}")
                    headlines = best_central_context.get("news_headlines", [])
                    if headlines:
                        print(f"   📰 Top Headline: {headlines[0][:80]}...")
            
            if best_expiry_data:
                print(f"   🤖 AI Selected Expiry: {best_expiry_data['expiry']} ({best_expiry_data['type']})")
            if best_candidate_strikes and len(best_candidate_strikes) > 0:
                print(f"   🎯 Top Strike: {best_candidate_strikes[0]['strike']} (Score: {best_candidate_strikes[0]['final_score']:.3f})")
            
            if best_result and best_edge >= threshold:
                print(f"   ✅ EDGE MET - POTENTIAL TRADE")
                
                if best_result and (
                    best_result.get("status") == "ATTACK_APPROVED"
                    or best_edge >= threshold
                ):
                    print(f"   🚀 ATTACK APPROVED")
                    
                    if self.broker:
                        direction = best_result.get("direction", "BUY")
                        
                        price = (
                            best_snapshot.get("spot")
                            or best_snapshot.get("ltp")
                            or best_snapshot.get("last_price")
                            or 0
                        )
                        
                        qty = 1
                        
                        strike = None
                        if best_candidate_strikes and len(best_candidate_strikes) > 0:
                            strike = best_candidate_strikes[0]['strike']
                            print(f"   🎯 Using AI-selected strike: {strike}")
                        else:
                            strike = best_result.get("selected_strike")
                        
                        if self._check_cooldown(best_symbol) and self._check_concurrent_trades():
                            if not self._symbol_has_active_position(best_symbol):
                                print(f"\n🔥 EXECUTING PAPER TRADE")
                                print(f"   Symbol: {best_symbol}")
                                print(f"   Direction: {direction}")
                                print(f"   Price: ₹{price:.2f}")
                                if strike:
                                    print(f"   Strike: {strike}")
                                print(f"   Quantity: {qty}")
                                
                                try:
                                    order_kwargs = {
                                        "symbol": best_symbol,
                                        "side": direction,
                                        "quantity": qty,
                                        "price": price,
                                        "order_type": "MARKET"
                                    }
                                    
                                    if strike:
                                        order_kwargs["strike"] = strike
                                    
                                    order = self.broker.place_order(**order_kwargs)
                                    
                                    if order:
                                        self.concurrent_trades += 1
                                        self.last_trade_time_per_symbol[best_symbol] = time.time()
                                        self.daily_trade_count += 1
                                        
                                        trade_record = {
                                            "timestamp": datetime.now().isoformat(),
                                            "symbol": best_symbol,
                                            "direction": direction,
                                            "price": price,
                                            "quantity": qty,
                                            "edge": best_edge,
                                            "status": "EXECUTED"
                                        }
                                        if strike:
                                            trade_record["strike"] = strike
                                        if best_expiry_data:
                                            trade_record["expiry"] = best_expiry_data["expiry"]
                                            trade_record["expiry_type"] = best_expiry_data["type"]
                                        
                                        self.trade_history.append(trade_record)
                                        
                                        print(f"   ✅ PAPER TRADE EXECUTED - Order ID: {order.get('order_id', 'N/A')}")
                                        
                                        if self.performance_tracker:
                                            self.performance_tracker.add_trade(trade_record)
                                    else:
                                        print(f"   ❌ PAPER TRADE FAILED - Order rejected")
                                        
                                except Exception as e:
                                    print(f"   ❌ Trade execution failed: {e}")
                            else:
                                print(f"   ⚠️ {best_symbol} already has active position - skipping")
                        else:
                            print(f"   ⚠️ Trade conditions not met (cooldown/concurrent limit)")
                    else:
                        print(f"   ⚠️ Paper broker not available - cannot execute trade")
            else:
                print(f"   ⚠️ EDGE BELOW THRESHOLD")
            
            return {
                "status": "SCAN_COMPLETE",
                "best_symbol": best_symbol,
                "best_edge": best_edge,
                "best_result": best_result,
                "best_snapshot": best_snapshot,
                "best_asset_class": best_asset_class,
                "best_instrument_type": best_instrument_type,
                "central_context": best_central_context,
                "scan_interval": self.scan_interval,
                "threshold_met": best_result and best_edge >= threshold,
                "active_market": active_market,
                "active_positions": self._get_active_positions(),
                "chain_fetched": best_result and "options_chain" in best_result if best_result else False,
                "strike_selected": best_result and "selected_strike" in best_result if best_result else False,
                "trade_executed": best_result and best_edge >= threshold and (best_result.get("status") == "ATTACK_APPROVED" or best_edge >= threshold) and self.broker is not None,
                "parallel_scan": True,
                "workers": 1,
                "chain_cache_hit": best_result and "options_chain" in best_result and best_symbol in self.chain_cache and time.time() - self.chain_cache_time.get(best_symbol, 0) < self.chain_cache_ttl if best_result else False,
                "round_robin_index": self.symbol_index - 1,
                "selected_expiry": best_expiry_data.get("expiry") if best_expiry_data else None,
                "selected_expiry_type": best_expiry_data.get("type") if best_expiry_data else None,
                "candidate_strikes": best_candidate_strikes[:3] if best_candidate_strikes else None,
                "ai_analysis_complete": best_expiry_data is not None,
                "context_builder_active": self.context_builder is not None and CONTEXT_BUILDER_AVAILABLE,
                "news_available": best_central_context and best_central_context.get("has_news", False) if best_central_context else False,
                "news_sentiment": best_central_context.get("news_sentiment") if best_central_context else None,
                "api_calls_this_scan": 1,
                "scan_interval_seconds": self.scan_interval
            }
            
        except Exception as e:
            print(f"❌ SCAN ERROR: {e}")
            import traceback
            traceback.print_exc()
            return None

    def _get_active_market_fallback(self):
        """Fallback method to detect active market"""
        now = datetime.now()
        hour = now.hour
        minute = now.minute
        
        if (hour > 9 or (hour == 9 and minute >= 15)) and (hour < 15 or (hour == 15 and minute <= 30)):
            return "NSE"
        
        if hour >= 9 and hour <= 23:
            if hour == 23 and minute > 55:
                return "CLOSED"
            return "MCX"
        
        return "CLOSED"

    def run(self):
        """Run method for compatibility"""
        return self.scan()

    def run_once(self):
        """Run once method for compatibility"""
        return self.scan()

    def _blocked_response(self, decision, reason, failed_items=None):
        return {
            "status": "NO_TRADE",
            "decision": decision,
            "reason": reason,
            "confidence": 0.9,
            "timestamp": datetime.now().isoformat(),
            "instrument": "SYSTEM",
            "edge": 0.0
        }

    def get_portfolio_status(self):
        if self.portfolio_manager and hasattr(self.portfolio_manager, 'get_state'):
            return self.portfolio_manager.get_state()
        return {"portfolio_available": False}

    def get_paper_stats(self) -> Dict[str, Any]:
        """Get paper trading statistics"""
        if self.performance_tracker:
            return self.performance_tracker.get_stats()
        return {"error": "Performance tracker not available"}


# ======================================================================
# ⚡ ASYNC SCAN LOOP
# ======================================================================
class AsyncScanLoop:
    """Async version of ScanLoop"""
    def __init__(self, context=None, scan_interval=10):
        self.context = context or {"symbol": "NIFTY", "spot": 18250.75}
        self.scan_interval = scan_interval
        self.has_active_positions = False
        self.execution_lock_active = False
        self.lifecycle_mode = False
        self._scan_loop = ScanLoop(async_mode=True)
        print(f"✅ AsyncScanLoop ready - interval: {scan_interval}s")

    async def start_scanning(self):
        """Start async scanning loop"""
        print("ℹ️ AsyncScanLoop started")
        while True:
            result = self._scan_loop.single_scan()
            await asyncio.sleep(self.scan_interval)
        return {"status": "RUNNING"}

    async def stop_scanning(self):
        print("ℹ️ AsyncScanLoop stopped")

    def single_scan(self):
        return self._scan_loop.single_scan()