"""
Trading Configuration – Central config file for the entire system
NEVER change MODE to "live" until system proves itself
"""

# ==================== SYSTEM MODE ====================
MODE = "paper"  # "paper" or "live" – DO NOT CHANGE UNTIL PROVEN

# ==================== LIVE DATA SETTINGS ====================
LIVE_TRADING_ENABLED = True  # 🔥 TRUE for Kotak Neo live data
USE_KOTAK_NEO = True         # 🔥 Use Kotak Neo for market data

# ==================== RISK MANAGEMENT ====================
RISK_PER_TRADE_PERCENT = 1.0        # % of capital per trade
MAX_CONCURRENT_TRADES = 3           # Maximum positions at once
COOLDOWN_MINUTES = 5                 # Minutes between trades per symbol

# ==================== EDGE THRESHOLDS ====================
INDEX_EDGE_THRESHOLD = 0.45          # 🔥 REDUCED FROM 0.52 - Index options (NIFTY, BANKNIFTY)
COMMODITY_EDGE_THRESHOLD = 0.35      # 🔥 REDUCED FROM 0.55 - Commodity futures
OPTIONS_EDGE_THRESHOLD = 0.45        # 🔥 REDUCED FROM 0.55 - Commodity options

# ==================== BANK NIFTY SPECIFIC ====================
BANKNIFTY_LIVE_THRESHOLD = 0.45      # 🔥 LOWER THRESHOLD FOR REAL BANK NIFTY DATA
ENABLE_LIVE_DATA = True              # 🔥 CHANGE TO True FOR REAL DATA

# ==================== RELIABILITY REQUIREMENTS ====================
MIN_TRADES_REQUIRED = 50              # Minimum trades before considering live
MIN_WINRATE = 52.0                     # Minimum winrate % for live
MAX_DRAWDOWN_PERCENT = 10.0            # Maximum drawdown % for live
MIN_PROFIT_FACTOR = 1.3                # Minimum profit factor for live

# ==================== CAPITAL ====================
PAPER_STARTING_CAPITAL = 100000        # ₹1,00,000 starting capital