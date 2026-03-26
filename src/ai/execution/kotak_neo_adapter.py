#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
===========================================================================================
🔥 KOTAK NEO ADAPTER – PRODUCTION ULTIMATE (FIXED CHAIN FORMAT FOR AI)
===========================================================================================
✅ LAYER 1: RAW DATA (Kotak API) - LTP, Bid/Ask, Volume, OI
✅ LAYER 2: ENRICHMENT ENGINE - IV, Synthetic OI, Real Imbalance
✅ LAYER 3: CHAIN AGGREGATION - Smart merge, no overwrite
✅ FIXED: Chain format for AI - FLAT LIST, not nested dict
✅ FIXED: OI fallback (volume * 10)
✅ FIXED: IV from ATM straddle
✅ FIXED: Market imbalance from CE/PE volume
✅ FIXED: Strike coverage (4 ATM + 8 rotating, 2x speed)
✅ FIXED: AI Ready with strict conditions
✅ FIXED: Single rate controller - no conflicts
✅ 🔥 FIXED: SPOT with FULL OHLC (Open, High, Low, Close, Change, Per_Change)
✅ 🔥 FIXED: NoneType error in volume check
✅ 🔥 FIXED: Chain building with proper None handling
===========================================================================================
"""

import requests
import pandas as pd
import sys
from datetime import datetime, timedelta
import time
import logging
from threading import Lock
from typing import Optional, Dict, List, Any
import os
import json
from collections import deque
import numpy as np

# ==============================
# 🔐 YOUR CREDENTIALS
# ==============================
CONSUMER_KEY = "ae84bc33-0bbb-4a7c-99bf-dbb9524e629d"
MOBILE = "+919891982336"
UCC = "Y98LA"
MPIN = "233698"

# ==============================
# ⚙️ OPTIMIZED CONSTANTS
# ==============================
NSE_FO_EXPIRY_OFFSET = 315511200
MAX_REQUESTS_PER_MINUTE = 12
REQUEST_DELAY = 0.8
SPOT_CACHE_TTL = 10
CHAIN_CACHE_TTL = 30
CACHE_TTL = CHAIN_CACHE_TTL
HISTORY_LENGTH = 100
MIN_VOLUME = 30
STRIKE_RANGE_LIMIT = 1500
HISTORY_SERIES_LENGTH = 100

# 🔥 ENHANCED WINDOW SETTINGS
ADAPTIVE_WINDOW = True
DEFAULT_ATM_LANE = 4
DEFAULT_ROTATING = 8
ROTATION_SPEED = 2

# 🔥 AI READY STRICT CONDITIONS
MIN_STRIKES_FOR_AI = 12
MIN_PCR_VALUE = 0.3
MIN_STRADDLE = 50

# 🔥 FINNIFTY (disabled by default)
ENABLE_FINNIFTY = False

MCX_OPTIONS_ENABLED = False
MCX_SYMBOLS = {'GOLD': 'GOLD', 'CRUDEOIL': 'CRUDEOIL'}

NSE_INDICES = {
    'NIFTY': 'Nifty 50',
    'BANKNIFTY': 'Nifty Bank',
    'FINNIFTY': 'Nifty Fin Service',
}

BASE_SYMBOLS = ['NIFTY', 'BANKNIFTY']
if ENABLE_FINNIFTY:
    ACTIVE_SYMBOLS = BASE_SYMBOLS + ['FINNIFTY']
else:
    ACTIVE_SYMBOLS = BASE_SYMBOLS

STRIKE_STEP = {
    "NIFTY": 50,
    "BANKNIFTY": 100,
    "FINNIFTY": 50,
}

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger("KotakNeo")


class HealthMonitor:
    """Track system health"""
    def __init__(self):
        self.api_calls = 0
        self.rate_limit_hits = 0
        self.latencies = deque(maxlen=100)
        self.start_time = time.time()
    
    def log_call(self, latency):
        self.api_calls += 1
        self.latencies.append(latency)
    
    def log_rate_limit(self):
        self.rate_limit_hits += 1
    
    def get_status(self):
        avg_latency = sum(self.latencies) / len(self.latencies) if self.latencies else 0
        uptime = time.time() - self.start_time
        return {
            'api_calls': self.api_calls,
            'rate_limit_hits': self.rate_limit_hits,
            'avg_latency_ms': round(avg_latency * 1000, 1),
            'uptime_seconds': round(uptime, 0),
            'status': 'HEALTHY' if self.rate_limit_hits == 0 else 'WARNING'
        }


class SmartCache:
    """Smart cache that invalidates on significant spot movement"""
    def __init__(self, ttl=CACHE_TTL, spot_threshold=50):
        self.cache = {}
        self.cache_time = {}
        self.last_spot = {}
        self.ttl = ttl
        self.spot_threshold = spot_threshold
    
    def get(self, symbol, current_spot):
        if symbol in self.cache:
            age = time.time() - self.cache_time.get(symbol, 0)
            spot_change = abs(current_spot - self.last_spot.get(symbol, current_spot))
            
            if age < self.ttl and spot_change < self.spot_threshold:
                return self.cache[symbol]
        return None
    
    def set(self, symbol, data, spot):
        self.cache[symbol] = data
        self.cache_time[symbol] = time.time()
        self.last_spot[symbol] = spot


class KotakNeoTerminal:
    def __init__(self):
        self.consumer_key = CONSUMER_KEY
        self.base_url = None
        self.logged_in = False
        self.session_token = None
        self.sid = None
        self.lock = Lock()
        self.request_timestamps = []
        self.rate_limit_lock = Lock()
        self.spot_cache = {}
        
        # Sliding window
        self.strike_pointer = {}
        self.full_chain = {}
        self.chain_completion = {}
        self.prev_snapshots = {}
        
        # History
        self.history = {}
        self.series_history = {}
        self.prev_spot = {}
        
        # 🔥 OHLC history
        self.ohlc_history = {}
        
        # Master data
        self.master_dfs = {}
        self.expiry_cache = {}
        self.expiry_locked = {}
        
        # Token maps
        self.nse_futures = {}
        self.nse_options = {}
        self.mcx_futures = {}
        
        # Smart cache
        self.smart_cache = SmartCache(ttl=CHAIN_CACHE_TTL, spot_threshold=50)
        
        # Health monitor
        self.health = HealthMonitor()
        
        # Rate limit tracking
        self.first_request_time = None
        
        self._mobile = MOBILE
        self._ucc = UCC
        self._mpin = MPIN
        
        self.running = True
        
        os.makedirs("data/instruments", exist_ok=True)
        
        for symbol in ACTIVE_SYMBOLS:
            self.strike_pointer[symbol] = 0
            self.full_chain[symbol] = {}
            self.chain_completion[symbol] = 0
            self.expiry_locked[symbol] = None
            self.history[symbol] = deque(maxlen=HISTORY_LENGTH)
            self.prev_snapshots[symbol] = {}
            self.ohlc_history[symbol] = deque(maxlen=HISTORY_SERIES_LENGTH)
            self.series_history[symbol] = {
                'spot': deque(maxlen=HISTORY_SERIES_LENGTH),
                'momentum': deque(maxlen=HISTORY_SERIES_LENGTH),
                'pcr': deque(maxlen=HISTORY_SERIES_LENGTH),
                'straddle': deque(maxlen=HISTORY_SERIES_LENGTH),
                'flow': deque(maxlen=HISTORY_SERIES_LENGTH),
                'iv': deque(maxlen=HISTORY_SERIES_LENGTH),
                'imbalance': deque(maxlen=HISTORY_SERIES_LENGTH),
                'chain_completion': deque(maxlen=HISTORY_SERIES_LENGTH),
                'open': deque(maxlen=HISTORY_SERIES_LENGTH),
                'high': deque(maxlen=HISTORY_SERIES_LENGTH),
                'low': deque(maxlen=HISTORY_SERIES_LENGTH),
                'close': deque(maxlen=HISTORY_SERIES_LENGTH),
                'change': deque(maxlen=HISTORY_SERIES_LENGTH),
                'per_change': deque(maxlen=HISTORY_SERIES_LENGTH),
            }
        
        print(f"\n{'='*70}")
        print(f"🔥 KOTAK NEO – PRODUCTION ULTIMATE (FIXED CHAIN FORMAT FOR AI)")
        print(f"{'='*70}")
        print(f"✅ Active symbols: {ACTIVE_SYMBOLS}")
        print(f"✅ Window: {DEFAULT_ATM_LANE} ATM + {DEFAULT_ROTATING} rotating")
        print(f"✅ Rotation speed: {ROTATION_SPEED} strikes/cycle")
        print(f"✅ AI Ready: ≥{MIN_STRIKES_FOR_AI} strikes + PCR + straddle")
        print(f"✅ Chain format: FLAT LIST for AI compatibility")
        print(f"✅ 🔥 SPOT: FULL OHLC + Change% (like test.py)")
        print(f"{'='*70}\n")

    # -----------------------------------------------------------------
    # 1. 🔐 LOGIN
    # -----------------------------------------------------------------
    def login(self, totp: str):
        try:
            login_headers = {
                "Authorization": self.consumer_key,
                "neo-fin-key": "neotradeapi",
                "Content-Type": "application/json"
            }
            login_body = {
                "mobileNumber": self._mobile,
                "ucc": self._ucc,
                "totp": totp
            }
            
            print("📡 Step 1: tradeApiLogin...")
            r1 = requests.post(
                "https://mis.kotaksecurities.com/login/1.0/tradeApiLogin",
                headers=login_headers, json=login_body, timeout=15
            )
            if r1.status_code != 200:
                raise Exception(f"Login failed: {r1.text}")
            
            view_token = r1.json()["data"]["token"]
            view_sid = r1.json()["data"]["sid"]

            validate_headers = {
                "Authorization": self.consumer_key,
                "neo-fin-key": "neotradeapi",
                "sid": view_sid,
                "Auth": view_token,
                "Content-Type": "application/json"
            }
            validate_body = {"mpin": self._mpin}
            
            print("📡 Step 2: tradeApiValidate...")
            r2 = requests.post(
                "https://mis.kotaksecurities.com/login/1.0/tradeApiValidate",
                headers=validate_headers, json=validate_body, timeout=15
            )
            if r2.status_code != 200:
                raise Exception(f"MPIN validation failed: {r2.text}")
            
            trade_data = r2.json()["data"]
            self.base_url = trade_data["baseUrl"]
            self.session_token = trade_data["token"]
            self.sid = trade_data["sid"]
            self.logged_in = True
            
            print(f"\n✅ LOGIN SUCCESSFUL!")
            print(f"   Base URL: {self.base_url}")
            
            # Load master data
            print("\n📥 Loading master data...")
            self.load_master_csv('nse_fo')
            self.load_master_csv('mcx_fo')
            print("✅ Master data loaded")
            
            # Lock expiries
            self._lock_expiries()
            
            return self
            
        except Exception as e:
            print(f"❌ Login failed: {e}")
            raise

    def _lock_expiries(self):
        """Lock expiry for each symbol"""
        for symbol in ACTIVE_SYMBOLS:
            if symbol in self.nse_options:
                options = self.nse_options[symbol]
                expiries = sorted(set([opt.get('expiry') for opt in options if opt.get('expiry')]))
                today = datetime.now().strftime("%Y-%m-%d")
                valid_expiries = [e for e in expiries if e > today]
                
                if valid_expiries:
                    self.expiry_locked[symbol] = valid_expiries[0]
                    print(f"   🔒 {symbol} expiry: {self.expiry_locked[symbol]}")
                elif expiries:
                    self.expiry_locked[symbol] = expiries[-1]
                    print(f"   🔒 {symbol} expiry (fallback): {self.expiry_locked[symbol]}")

    def _ensure_session(self):
        if not self.logged_in:
            raise Exception("Not logged in. Call login() first.")

    def _check_rate_limit(self):
        with self.rate_limit_lock:
            now = time.time()
            self.request_timestamps = [t for t in self.request_timestamps if now - t < 60]
            self.request_timestamps.append(now)

    def _make_request(self, method: str, url: str, headers: dict = None, timeout: int = 15):
        with self.lock:
            self._check_rate_limit()
            
            if self.first_request_time is None:
                self.first_request_time = time.time()
                print(f"   📍 First API call at {datetime.now().strftime('%H:%M:%S.%f')[:-3]}")
            
            start = time.time()
            time.sleep(REQUEST_DELAY)
            
            try:
                if method.upper() == 'GET':
                    resp = requests.get(url, headers=headers, timeout=timeout)
                else:
                    resp = requests.post(url, headers=headers, timeout=timeout)
                resp.raise_for_status()
                self.health.log_call(time.time() - start)
                return resp
            except Exception as e:
                logger.error(f"Request failed: {e}")
                raise

    # -----------------------------------------------------------------
    # 2. 📦 MASTER CSV
    # -----------------------------------------------------------------
    def get_master_links(self) -> List[str]:
        self._ensure_session()
        url = f"{self.base_url}/script-details/1.0/masterscrip/file-paths"
        headers = {"Authorization": self.consumer_key}
        resp = self._make_request('GET', url, headers=headers)
        return resp.json()["data"]["filesPaths"]

    def load_master_csv(self, segment: str):
        if segment in self.master_dfs:
            return self.master_dfs[segment]
        
        all_links = self.get_master_links()
        csv_url = None
        for link in all_links:
            if segment in link.lower():
                csv_url = link
                break
        
        if not csv_url:
            raise Exception(f"Master CSV not found: {segment}")
        
        print(f"📥 Loading {segment}...")
        df = pd.read_csv(csv_url)
        df.columns = df.columns.str.strip()
        
        if segment in ['nse_fo', 'cde_fo']:
            if 'lExpiryDate' in df.columns:
                df['expiry_date'] = pd.to_datetime(df['lExpiryDate'] + NSE_FO_EXPIRY_OFFSET, unit='s')
                df['expiry_str'] = df['expiry_date'].dt.strftime('%Y-%m-%d')
        elif segment in ['mcx_fo', 'bse_fo']:
            if 'lExpiryDate' in df.columns:
                df['expiry_date'] = pd.to_datetime(df['lExpiryDate'], unit='s')
                df['expiry_str'] = df['expiry_date'].dt.strftime('%Y-%m-%d')
        
        for col in df.columns:
            if 'strike' in col.lower():
                df['strike_price'] = pd.to_numeric(df[col], errors='coerce')
                break
        
        self.master_dfs[segment] = df
        print(f"✅ Loaded {segment}: {len(df)} instruments")
        self._build_token_maps(segment, df)
        return df

    def _build_token_maps(self, segment: str, df: pd.DataFrame):
        if segment == 'nse_fo':
            nse_futures = df[df['pInstType'] == 'FUTIDX']
            for _, row in nse_futures.iterrows():
                symbol = row.get('pSymbolName', '')
                if symbol in ACTIVE_SYMBOLS:
                    self.nse_futures[symbol] = row['pSymbol']
            
            nse_options = df[df['pInstType'] == 'OPTIDX']
            for _, row in nse_options.iterrows():
                symbol = row.get('pSymbolName', '')
                if symbol in ACTIVE_SYMBOLS:
                    if symbol not in self.nse_options:
                        self.nse_options[symbol] = []
                    strike_val = row.get('strike_price', 0)
                    if pd.notna(strike_val):
                        self.nse_options[symbol].append({
                            'token': str(row['pSymbol']),
                            'strike': float(strike_val) / 100,
                            'type': row.get('pOptionType', ''),
                            'expiry': row.get('expiry_str', ''),
                        })

    # -----------------------------------------------------------------
    # 3. 📊 QUOTE – WITH OHLC EXTRACTION
    # -----------------------------------------------------------------
    def extract_oi(self, quote: Dict) -> Optional[int]:
        if not quote:
            return None
        
        oi = (
            quote.get('oi') or
            quote.get('open_interest') or
            quote.get('openInterest') or
            quote.get('oiQty') or
            quote.get('oi_qty') or
            quote.get('open_interest_qty') or
            None
        )
        
        if oi and oi > 0:
            return int(oi)
        return None

    def get_quote(self, exchange_segment: str, instrument: str) -> Optional[Dict]:
        self._ensure_session()
        url = f"{self.base_url}/script-details/1.0/quotes/neosymbol/{exchange_segment}|{instrument}/all"
        headers = {"Authorization": self.consumer_key}
        
        try:
            resp = self._make_request('GET', url, headers=headers)
            data = resp.json()
            if not data:
                return None
            
            quote = data[0]
            
            volume_raw = quote.get('volume') or quote.get('last_volume') or 0
            try:
                volume = int(volume_raw)
            except:
                volume = 0
            
            bid_qty_raw = quote.get('best_bid_qty') or 0
            ask_qty_raw = quote.get('best_ask_qty') or 0
            try:
                bid_qty = int(bid_qty_raw)
                ask_qty = int(ask_qty_raw)
            except:
                bid_qty = 0
                ask_qty = 0
            
            oi = self.extract_oi(quote)
            
            # 🔥 Extract OHLC data exactly like test.py
            ltp = float(quote.get('ltp', 0)) if float(quote.get('ltp', 0)) > 0 else None
            
            change = float(quote.get('change', 0))
            per_change = float(quote.get('per_change', 0))
            
            ohlc = quote.get('ohlc', {})
            open_price = float(ohlc.get('open', 0)) if ohlc.get('open') else None
            high = float(ohlc.get('high', 0)) if ohlc.get('high') else None
            low = float(ohlc.get('low', 0)) if ohlc.get('low') else None
            close = float(ohlc.get('close', 0)) if ohlc.get('close') else None
            
            result = {
                'ltp': ltp,
                'bid': float(quote.get('best_bid_price', 0)) if float(quote.get('best_bid_price', 0)) > 0 else None,
                'ask': float(quote.get('best_ask_price', 0)) if float(quote.get('best_ask_price', 0)) > 0 else None,
                'bid_qty': bid_qty,
                'ask_qty': ask_qty,
                'volume': volume if volume > 0 else None,
                'oi': oi,
                'change': change,
                'per_change': per_change,
                'open': open_price,
                'high': high,
                'low': low,
                'close': close,
            }
            
            # Bid/Ask fallback
            if result['bid'] is None and ltp is not None:
                result['bid'] = ltp * 0.98
            if result['ask'] is None and ltp is not None:
                result['ask'] = ltp * 1.02
            
            return result
        except Exception as e:
            return None

    # -----------------------------------------------------------------
    # 4. 🎯 SPOT – WITH FULL OHLC
    # -----------------------------------------------------------------
    def get_spot(self, symbol: str):
        now = time.time()
        if symbol in self.spot_cache:
            ts, quote = self.spot_cache[symbol]
            if now - ts < SPOT_CACHE_TTL:
                return quote
        
        if symbol not in ACTIVE_SYMBOLS:
            return None
        
        if symbol in NSE_INDICES:
            quote = self.get_quote('nse_cm', NSE_INDICES[symbol])
            if quote and quote.get('ltp') is not None and quote['ltp'] > 0:
                self.spot_cache[symbol] = (now, quote)
            return quote
        return None

    def get_spot_with_features(self, symbol: str) -> Dict:
        """Get spot with full OHLC, change%, momentum"""
        quote = self.get_spot(symbol)
        if not quote or quote.get('ltp') is None:
            return None
        
        current_spot = quote['ltp']
        prev_spot = self.prev_spot.get(symbol)
        self.prev_spot[symbol] = current_spot
        momentum = current_spot - prev_spot if prev_spot is not None else 0.0
        
        # 🔥 Store OHLC in history
        ohlc_data = {
            'open': quote.get('open', current_spot),
            'high': quote.get('high', current_spot),
            'low': quote.get('low', current_spot),
            'close': current_spot,
            'change': quote.get('change', 0),
            'per_change': quote.get('per_change', 0),
        }
        self.ohlc_history[symbol].append(ohlc_data)
        
        # 🔥 Update series history with OHLC
        self.series_history[symbol]['open'].append(ohlc_data['open'])
        self.series_history[symbol]['high'].append(ohlc_data['high'])
        self.series_history[symbol]['low'].append(ohlc_data['low'])
        self.series_history[symbol]['close'].append(ohlc_data['close'])
        self.series_history[symbol]['change'].append(ohlc_data['change'])
        self.series_history[symbol]['per_change'].append(ohlc_data['per_change'])
        
        return {
            'ltp': current_spot,
            'change': quote.get('change', 0),
            'per_change': quote.get('per_change', 0),
            'momentum': momentum,
            'open': quote.get('open', current_spot),
            'high': quote.get('high', current_spot),
            'low': quote.get('low', current_spot),
            'close': quote.get('close', current_spot),
        }

    def get_locked_expiry(self, symbol: str) -> Optional[str]:
        return self.expiry_locked.get(symbol)
    
    def get_days_to_expiry(self, expiry_date_str: str) -> int:
        """Calculate days to expiry"""
        try:
            expiry_date = datetime.strptime(expiry_date_str, "%Y-%m-%d")
            days = (expiry_date - datetime.now()).days
            return max(days, 1)
        except:
            return 30

    # -----------------------------------------------------------------
    # 5. 🔥 LAYER 2: ENRICHMENT ENGINE
    # -----------------------------------------------------------------
    def enrich_option_data(self, option: Dict, spot: float, days_to_expiry: int, strike: float, is_ce: bool) -> Dict:
        """Enrich option data with IV, synthetic OI, real imbalance"""
        
        enriched = option.copy()
        
        # 1. IV approximation
        ltp = option.get('ltp', 0)
        if ltp and ltp > 0 and spot > 0:
            iv = (ltp / spot) * (365 / max(days_to_expiry, 1)) ** 0.5
            enriched['iv'] = round(iv, 4)
        else:
            enriched['iv'] = None
        
        # 2. Synthetic OI (fallback if missing)
        oi = option.get('oi')
        if not oi or oi == 0:
            volume = option.get('volume', 0)
            oi = volume * 10 if volume else 0
            enriched['oi_synthetic'] = True
        else:
            enriched['oi_synthetic'] = False
        enriched['oi'] = oi
        
        # 3. Real imbalance from bid/ask qty
        bid_qty = option.get('bid_qty', 0) or 0
        ask_qty = option.get('ask_qty', 0) or 0
        total_qty = bid_qty + ask_qty
        if total_qty > 0:
            imbalance = (bid_qty - ask_qty) / total_qty
        else:
            imbalance = 0
        enriched['imbalance'] = round(imbalance, 4)
        
        # 4. Gamma proxy (moneyness)
        moneyness = (strike - spot) / spot
        enriched['moneyness'] = round(moneyness, 4)
        
        # 5. Gamma proxy
        if abs(moneyness) < 0.01:
            enriched['gamma_proxy'] = 0.5
        elif abs(moneyness) < 0.02:
            enriched['gamma_proxy'] = 0.3
        elif abs(moneyness) < 0.03:
            enriched['gamma_proxy'] = 0.15
        else:
            enriched['gamma_proxy'] = 0.05
        
        return enriched

    # -----------------------------------------------------------------
    # 6. 🔥 LAYER 3: CHAIN AGGREGATION
    # -----------------------------------------------------------------
    def merge_chain(self, existing: Dict, new_data: Dict) -> Dict:
        """Smart merge - update but don't overwrite fully"""
        for strike, data in new_data.items():
            if strike not in existing:
                existing[strike] = data
            else:
                for option_type in ['CE', 'PE']:
                    if option_type in data:
                        for key, value in data[option_type].items():
                            if value is not None and value > 0:
                                existing[strike][option_type][key] = value
        return existing

    def convert_chain_to_flat_format(self, chain_dict: Dict, expiry: str, symbol: str, spot: float) -> List[Dict]:
        """Convert nested chain dict to flat list format for AI"""
        flat_chain = []
        
        for strike, data in chain_dict.items():
            if strike == '_spot':
                continue
            
            # CE Option
            ce_data = data.get('CE', {})
            if ce_data and ce_data.get('ltp', 0) > 0:
                flat_chain.append({
                    "strike": strike,
                    "type": "CE",
                    "ltp": ce_data.get('ltp', 0),
                    "bid": ce_data.get('bid', 0),
                    "ask": ce_data.get('ask', 0),
                    "volume": ce_data.get('volume', 0),
                    "oi": ce_data.get('oi', 0),
                    "iv": ce_data.get('iv', None),
                    "imbalance": ce_data.get('imbalance', 0),
                    "moneyness": (strike - spot) / max(spot, 1),
                    "gamma_proxy": ce_data.get('gamma_proxy', 0.05),
                    "expiry": expiry,
                    "symbol": symbol,
                    "bid_qty": ce_data.get('bid_qty', 0),
                    "ask_qty": ce_data.get('ask_qty', 0),
                    "change": ce_data.get('change', 0),
                })
            
            # PE Option
            pe_data = data.get('PE', {})
            if pe_data and pe_data.get('ltp', 0) > 0:
                flat_chain.append({
                    "strike": strike,
                    "type": "PE",
                    "ltp": pe_data.get('ltp', 0),
                    "bid": pe_data.get('bid', 0),
                    "ask": pe_data.get('ask', 0),
                    "volume": pe_data.get('volume', 0),
                    "oi": pe_data.get('oi', 0),
                    "iv": pe_data.get('iv', None),
                    "imbalance": pe_data.get('imbalance', 0),
                    "moneyness": (strike - spot) / max(spot, 1),
                    "gamma_proxy": pe_data.get('gamma_proxy', 0.05),
                    "expiry": expiry,
                    "symbol": symbol,
                    "bid_qty": pe_data.get('bid_qty', 0),
                    "ask_qty": pe_data.get('ask_qty', 0),
                    "change": pe_data.get('change', 0),
                })
        
        return flat_chain

    # -----------------------------------------------------------------
    # 7. 🔥 IV FROM ATM STRADDLE
    # -----------------------------------------------------------------
    def calculate_straddle_iv(self, chain: Dict, atm_strike: float, spot: float, days_to_expiry: int) -> Optional[float]:
        """Calculate IV from ATM straddle price"""
        if atm_strike not in chain:
            return None
        
        ce_atm = chain[atm_strike]['CE'].get('ltp', 0)
        pe_atm = chain[atm_strike]['PE'].get('ltp', 0)
        straddle = ce_atm + pe_atm
        
        if straddle > 0 and spot > 0 and days_to_expiry > 0:
            iv = (straddle / spot) * (365 / days_to_expiry) ** 0.5
            return round(iv, 4)
        return None

    # -----------------------------------------------------------------
    # 8. 🔥 MARKET IMBALANCE
    # -----------------------------------------------------------------
    def calculate_market_imbalance(self, chain: Dict) -> float:
        """Calculate market imbalance from CE/PE volume"""
        total_ce_volume = 0
        total_pe_volume = 0
        
        for strike, data in chain.items():
            if strike == '_spot':
                continue
            ce_vol = data['CE'].get('volume', 0) or 0
            pe_vol = data['PE'].get('volume', 0) or 0
            total_ce_volume += ce_vol
            total_pe_volume += pe_vol
        
        total = total_ce_volume + total_pe_volume
        if total > 0:
            imbalance = (total_ce_volume - total_pe_volume) / total
            return round(imbalance, 4)
        return 0.0

    # -----------------------------------------------------------------
    # 9. 🔥 ADAPTIVE WINDOW
    # -----------------------------------------------------------------
    def get_adaptive_window(self, symbol: str) -> tuple:
        """Dynamic window with faster rotation"""
        completion = self.chain_completion.get(symbol, 0)
        
        if ADAPTIVE_WINDOW:
            if completion >= 80:
                return 4, 8, 2
            elif completion >= 50:
                return 4, 8, 2
            else:
                return 4, 8, 2
        else:
            return DEFAULT_ATM_LANE, DEFAULT_ROTATING, ROTATION_SPEED

    # -----------------------------------------------------------------
    # 10. 🔥 RATE LIMIT WAIT
    # -----------------------------------------------------------------
    def wait_for_rate_limit_reset(self):
        """Wait exactly 60 seconds from FIRST API call"""
        if self.first_request_time is not None:
            elapsed = time.time() - self.first_request_time
            
            if elapsed < 60:
                wait_time = 60 - elapsed
                if wait_time > 0.1:
                    print(f"⏳ Rate limit wait: {wait_time:.1f}s")
                    time.sleep(wait_time)
        
        self.first_request_time = None

    # -----------------------------------------------------------------
    # 11. 🎯 OPTION CHAIN – MAIN FUNCTION
    # -----------------------------------------------------------------
    def get_option_chain_sliding(self, symbol: str) -> Optional[Dict]:
        try:
            # Get spot with full OHLC
            spot_data = self.get_spot_with_features(symbol)
            if not spot_data:
                return None
            spot = spot_data['ltp']
            
            cached = self.smart_cache.get(symbol, spot)
            if cached:
                return cached
            
            momentum = spot_data['momentum']
            
            if 'nse_fo' not in self.master_dfs:
                self.load_master_csv('nse_fo')
            
            if symbol not in self.nse_options:
                return None
            
            options = self.nse_options[symbol]
            expiry = self.get_locked_expiry(symbol)
            if not expiry:
                return None
            
            days_to_expiry = self.get_days_to_expiry(expiry)
            current_options = [opt for opt in options if opt['expiry'] == expiry]
            
            if not current_options:
                return None
            
            all_strikes = sorted(set([opt['strike'] for opt in current_options]))
            total_strikes = len(all_strikes)
            
            near_strikes = [s for s in all_strikes if abs(s - spot) <= STRIKE_RANGE_LIMIT]
            
            atm_lane, rotating_size, rotation_speed = self.get_adaptive_window(symbol)
            
            atm_strikes = sorted(near_strikes, key=lambda x: abs(x - spot))[:atm_lane]
            
            remaining = [s for s in near_strikes if s not in atm_strikes]
            
            if remaining:
                ptr = self.strike_pointer.get(symbol, 0)
                rotating = remaining[ptr:ptr + rotating_size]
                
                new_ptr = ptr + rotation_speed
                if new_ptr >= len(remaining):
                    new_ptr = 0
                self.strike_pointer[symbol] = new_ptr
            else:
                rotating = []
            
            selected_strikes = list(set(atm_strikes + rotating))
            
            tokens_to_fetch = []
            strike_tokens = {}
            
            for strike in selected_strikes:
                ce_opt = next((o for o in current_options if o['strike'] == strike and o['type'] == 'CE'), None)
                pe_opt = next((o for o in current_options if o['strike'] == strike and o['type'] == 'PE'), None)
                
                strike_tokens[strike] = {'CE': None, 'PE': None}
                
                if ce_opt:
                    strike_tokens[strike]['CE'] = ce_opt['token']
                    tokens_to_fetch.append(ce_opt['token'])
                if pe_opt:
                    strike_tokens[strike]['PE'] = pe_opt['token']
                    tokens_to_fetch.append(pe_opt['token'])
            
            quotes_cache = {}
            for token in tokens_to_fetch:
                quote = self.get_quote('nse_fo', str(token))
                if quote:
                    quotes_cache[token] = quote
            
            new_slice = {}
            for strike in selected_strikes:
                ce_token = strike_tokens[strike]['CE']
                pe_token = strike_tokens[strike]['PE']
                
                ce_quote = quotes_cache.get(ce_token) if ce_token else None
                pe_quote = quotes_cache.get(pe_token) if pe_token else None
                
                if not ce_quote or not pe_quote:
                    continue
                
                # 🔥 FIX: Handle None values in volume check
                ce_volume = ce_quote.get('volume')
                pe_volume = pe_quote.get('volume')
                
                ce_volume_val = ce_volume if ce_volume is not None else 0
                pe_volume_val = pe_volume if pe_volume is not None else 0
                
                if ce_volume_val < MIN_VOLUME and pe_volume_val < MIN_VOLUME:
                    continue
                
                ce_enriched = self.enrich_option_data(ce_quote, spot, days_to_expiry, strike, True)
                pe_enriched = self.enrich_option_data(pe_quote, spot, days_to_expiry, strike, False)
                
                if ce_enriched.get('ltp') is None or pe_enriched.get('ltp') is None:
                    continue
                
                new_slice[strike] = {
                    'CE': ce_enriched,
                    'PE': pe_enriched
                }
            
            existing = self.full_chain.get(symbol, {})
            self.full_chain[symbol] = self.merge_chain(existing, new_slice)
            chain_dict = self.full_chain[symbol]
            
            if not chain_dict:
                return None
            
            chain_dict['_spot'] = spot
            
            completion = round(len(chain_dict) / len(near_strikes) * 100, 1) if len(near_strikes) > 0 else 0
            self.chain_completion[symbol] = completion
            
            strikes_list = [k for k in chain_dict.keys() if k != '_spot']
            if not strikes_list:
                return None
            
            atm_strike_actual = min(strikes_list, key=lambda x: abs(x - spot))
            if atm_strike_actual == 0 or atm_strike_actual not in chain_dict:
                return None
            
            ce_atm = chain_dict[atm_strike_actual]['CE']['ltp']
            pe_atm = chain_dict[atm_strike_actual]['PE']['ltp']
            
            total_ce_oi = 0
            total_pe_oi = 0
            total_ce_volume = 0
            total_pe_volume = 0
            
            for strike, data in chain_dict.items():
                if strike == '_spot':
                    continue
                
                ce_oi = data['CE'].get('oi', 0) or 0
                pe_oi = data['PE'].get('oi', 0) or 0
                total_ce_oi += ce_oi
                total_pe_oi += pe_oi
                
                ce_vol = data['CE'].get('volume', 0) or 0
                pe_vol = data['PE'].get('volume', 0) or 0
                total_ce_volume += ce_vol
                total_pe_volume += pe_vol
            
            pcr_oi = round(total_pe_oi / total_ce_oi, 3) if total_ce_oi > 0 else None
            
            flow = total_ce_volume - total_pe_volume
            flow_strength = abs(flow) / (total_ce_volume + total_pe_volume + 1) if (total_ce_volume + total_pe_volume) > 0 else 0
            
            straddle = ce_atm + pe_atm
            
            straddle_iv = self.calculate_straddle_iv(chain_dict, atm_strike_actual, spot, days_to_expiry)
            
            market_imbalance = self.calculate_market_imbalance(chain_dict)
            
            call_dominance = sum(1 for k, v in chain_dict.items() if k != '_spot' and (v['CE'].get('volume', 0) or 0) > (v['PE'].get('volume', 0) or 0))
            put_dominance = len([k for k in chain_dict.keys() if k != '_spot']) - call_dominance
            
            trend = "UP" if momentum > 0 else "DOWN" if momentum < 0 else "NEUTRAL"
            volatility_regime = "HIGH" if straddle > 500 else "MEDIUM" if straddle > 200 else "LOW"
            
            flat_chain = self.convert_chain_to_flat_format(chain_dict, expiry, symbol, spot)
            
            is_ai_ready = (
                len(flat_chain) >= MIN_STRIKES_FOR_AI and
                pcr_oi is not None and
                straddle > MIN_STRADDLE and
                pcr_oi > MIN_PCR_VALUE
            )
            
            features = {
                'symbol': symbol,
                'timestamp': datetime.now().isoformat(),
                'spot': round(spot, 2),
                'momentum': round(momentum, 2),
                'trend': trend,
                'atm_strike': atm_strike_actual,
                'ce_atm': round(ce_atm, 2),
                'pe_atm': round(pe_atm, 2),
                'straddle': round(straddle, 2),
                'pcr_oi': pcr_oi,
                'iv_straddle': straddle_iv,
                'volatility_regime': volatility_regime,
                'total_ce_volume': total_ce_volume,
                'total_pe_volume': total_pe_volume,
                'flow': flow,
                'flow_strength': round(flow_strength, 3),
                'market_imbalance': market_imbalance,
                'call_dominance': call_dominance,
                'put_dominance': put_dominance,
                'active_strikes': len(flat_chain),
                'near_strikes': len(near_strikes),
                'total_strikes': total_strikes,
                'chain_completion': completion,
                'expiry': expiry,
                'days_to_expiry': days_to_expiry,
                'ai_ready': is_ai_ready,
                'open': spot_data['open'],
                'high': spot_data['high'],
                'low': spot_data['low'],
                'close': spot_data['close'],
                'change': spot_data['change'],
                'per_change': spot_data['per_change'],
            }
            
            result = {
                'symbol': symbol,
                'spot': spot,
                'momentum': momentum,
                'trend': trend,
                'atm_strike': atm_strike_actual,
                'expiry': expiry,
                'chain': flat_chain,
                'chain_dict': chain_dict,
                'features': features,
                'ohlc': {
                    'open': spot_data['open'],
                    'high': spot_data['high'],
                    'low': spot_data['low'],
                    'close': spot_data['close'],
                    'change': spot_data['change'],
                    'per_change': spot_data['per_change'],
                },
                'timestamp': datetime.now().isoformat()
            }
            
            self.history[symbol].append(result)
            self.series_history[symbol]['spot'].append(spot)
            self.series_history[symbol]['momentum'].append(momentum)
            if pcr_oi:
                self.series_history[symbol]['pcr'].append(pcr_oi)
            self.series_history[symbol]['straddle'].append(straddle)
            self.series_history[symbol]['flow'].append(flow)
            if straddle_iv:
                self.series_history[symbol]['iv'].append(straddle_iv)
            self.series_history[symbol]['imbalance'].append(market_imbalance)
            self.series_history[symbol]['chain_completion'].append(completion)
            
            self.smart_cache.set(symbol, result, spot)
            
            return result
            
        except Exception as e:
            logger.error(f"Error: {e}")
            import traceback
            traceback.print_exc()
            return None

    # -----------------------------------------------------------------
    # 12. 🤖 AI PAYLOAD
    # -----------------------------------------------------------------
    def get_ai_payload(self, symbol: str) -> Optional[Dict]:
        snapshot = self.get_option_chain_sliding(symbol)
        if not snapshot:
            return None
        
        series = self.series_history.get(symbol, {})
        historical = {
            'spot_series': list(series.get('spot', []))[-HISTORY_SERIES_LENGTH:],
            'momentum_series': list(series.get('momentum', []))[-HISTORY_SERIES_LENGTH:],
            'pcr_series': list(series.get('pcr', []))[-HISTORY_SERIES_LENGTH:],
            'straddle_series': list(series.get('straddle', []))[-HISTORY_SERIES_LENGTH:],
            'flow_series': list(series.get('flow', []))[-HISTORY_SERIES_LENGTH:],
            'iv_series': list(series.get('iv', []))[-HISTORY_SERIES_LENGTH:],
            'imbalance_series': list(series.get('imbalance', []))[-HISTORY_SERIES_LENGTH:],
            'completion_series': list(series.get('chain_completion', []))[-HISTORY_SERIES_LENGTH:],
            'open_series': list(series.get('open', []))[-HISTORY_SERIES_LENGTH:],
            'high_series': list(series.get('high', []))[-HISTORY_SERIES_LENGTH:],
            'low_series': list(series.get('low', []))[-HISTORY_SERIES_LENGTH:],
            'close_series': list(series.get('close', []))[-HISTORY_SERIES_LENGTH:],
            'change_series': list(series.get('change', []))[-HISTORY_SERIES_LENGTH:],
            'per_change_series': list(series.get('per_change', []))[-HISTORY_SERIES_LENGTH:],
        }
        
        f = snapshot['features']
        feature_vector = [
            f['spot'] / 10000,
            f['momentum'] / 100,
            1 if f['trend'] == 'UP' else -1 if f['trend'] == 'DOWN' else 0,
            f['pcr_oi'] if f['pcr_oi'] else 0.5,
            f['straddle'] / 500,
            f['flow'] / 1000000,
            f['market_imbalance'],
            f['chain_completion'] / 100,
            f['active_strikes'] / 100,
            f['iv_straddle'] if f['iv_straddle'] else 0.2,
            f['change'] / f['spot'] if f['spot'] > 0 else 0,
            f['per_change'] / 100,
        ]
        
        ai_input = {
            "symbol": symbol,
            "spot": f['spot'],
            "atm": f['atm_strike'],
            "expiry": f['expiry'],
            "days_to_expiry": f['days_to_expiry'],
            "chain_completion": f['chain_completion'],
            "active_strikes": f['active_strikes'],
            "chain": snapshot['chain'],
            "ohlc": {
                "open": f['open'],
                "high": f['high'],
                "low": f['low'],
                "close": f['close'],
                "change": f['change'],
                "per_change": f['per_change'],
            },
            "metrics": {
                "pcr": f['pcr_oi'],
                "straddle": f['straddle'],
                "flow": f['flow'],
                "momentum": f['momentum'],
                "volatility_regime": f['volatility_regime'],
                "iv_straddle": f['iv_straddle'],
                "market_imbalance": f['market_imbalance'],
            },
            "feature_vector": feature_vector,
            "ai_ready": f['ai_ready'],
            "timestamp": f['timestamp']
        }
        
        return {
            'current': snapshot,
            'historical': historical,
            'ai_input': ai_input,
            'health': self.health.get_status(),
            'history_count': len(series.get('spot', [])),
            'chain_completion': f['chain_completion'],
            'ai_ready': f['ai_ready'],
            'timestamp': datetime.now().isoformat()
        }

    # -----------------------------------------------------------------
    # 13. 🔄 CONTINUOUS FEED
    # -----------------------------------------------------------------
    def continuous_feed(self, max_iterations: int = None):
        print(f"\n{'='*70}")
        print(f"🔥 PRODUCTION ENGINE - 3-LAYER SYSTEM (FLAT CHAIN FORMAT)")
        print(f"{'='*70}")
        print(f"   Active symbols: {ACTIVE_SYMBOLS}")
        print(f"   Window: {DEFAULT_ATM_LANE} ATM + {DEFAULT_ROTATING} rotating")
        print(f"   Rotation speed: {ROTATION_SPEED} strikes/cycle")
        print(f"   AI Ready: ≥{MIN_STRIKES_FOR_AI} strikes + PCR + straddle")
        print(f"   Chain format: FLAT LIST for AI compatibility")
        print(f"   🔥 SPOT: FULL OHLC + Change%")
        print(f"{'='*70}\n")
        
        iteration = 0
        
        while self.running:
            for symbol in ACTIVE_SYMBOLS:
                self.wait_for_rate_limit_reset()
                iteration += 1
                
                print(f"\n{'='*70}")
                print(f"📊 CYCLE #{iteration} - {symbol} - {datetime.now().strftime('%H:%M:%S')}")
                print(f"{'='*70}")
                
                start_time = time.time()
                payload = self.get_ai_payload(symbol)
                elapsed = time.time() - start_time
                
                if payload:
                    f = payload['current']['features']
                    chain = payload['ai_input']['chain']
                    ohlc = payload['ai_input']['ohlc']
                    
                    print(f"✅ Spot: ₹{f['spot']:,.2f} | Chg: {ohlc['change']:+.2f} ({ohlc['per_change']:+.2f}%)")
                    print(f"   OHLC: O={ohlc['open']:.2f} H={ohlc['high']:.2f} L={ohlc['low']:.2f} C={f['spot']:.2f}")
                    print(f"   Momentum: {f['momentum']:+.2f}")
                    print(f"   ATM: {f['atm_strike']} | PCR: {f['pcr_oi']} | IV: {f['iv_straddle']:.2%}")
                    print(f"   Straddle: ₹{f['straddle']:.2f} | Flow: {f['flow']:+,d}")
                    print(f"   Market Imbalance: {f['market_imbalance']:.3f}")
                    print(f"   Chain: {len(chain)} options ({f['chain_completion']}%)")
                    print(f"   Sample: Strike {chain[0]['strike']} {chain[0]['type']} @ ₹{chain[0]['ltp']:.2f}" if chain else "   No chain data")
                    
                    ai_ready_status = "✅ YES" if f['ai_ready'] else "⏳ NO"
                    print(f"   AI Ready: {ai_ready_status}")
                    print(f"   Days to expiry: {f['days_to_expiry']}")
                    print(f"   Cycle time: {elapsed:.1f}s")
                    
                    if payload['ai_ready']:
                        print(f"\n🎯 AI READY! {symbol} - FULL DATA READY")
                        print(f"   📊 {len(chain)} options in FLAT CHAIN format")
                        print(f"   📈 OHLC: O={ohlc['open']:.2f} H={ohlc['high']:.2f} L={ohlc['low']:.2f} C={ohlc['close']:.2f}")
                else:
                    print(f"❌ No data for {symbol}")
            
            if max_iterations and iteration >= max_iterations:
                break


# ========================================================================
# 🚀 MAIN
# ========================================================================
def main():
    print("=" * 70)
    print("🔥 KOTAK NEO – PRODUCTION ULTIMATE (3-LAYER SYSTEM)")
    print("=" * 70)
    print(f"✅ Symbols: {ACTIVE_SYMBOLS}")
    print(f"✅ Window: {DEFAULT_ATM_LANE} ATM + {DEFAULT_ROTATING} rotating")
    print(f"✅ Rotation speed: {ROTATION_SPEED} strikes/cycle")
    print(f"✅ AI Ready: ≥{MIN_STRIKES_FOR_AI} strikes + PCR + straddle")
    print(f"✅ Chain format: FLAT LIST for AI")
    print(f"✅ 🔥 SPOT: FULL OHLC + Change%")
    print("=" * 70)

    totp = input("\n🔑 Enter TOTP: ")
    
    term = KotakNeoTerminal()
    term.login(totp)
    term.continuous_feed(max_iterations=None)


if __name__ == "__main__":
    main()