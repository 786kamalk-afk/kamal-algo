# ==================== SYSTEM MODE ====================
MODE = "paper"  # 🔥 PAPER MODE - No real trades, only simulation

# ==================== LIVE DATA SETTINGS ====================
LIVE_TRADING_ENABLED = False      # 🔥 FALSE - No real money trades
USE_KOTAK_NEO = True               # ✅ TRUE - Use Kotak Neo for live data
ENABLE_LIVE_DATA = True             # ✅ TRUE - Fetch live prices for scanning

# ==================== RISK MANAGEMENT ====================
RISK_PER_TRADE_PERCENT = 1.0        # 1% of capital per paper trade
MAX_CONCURRENT_TRADES = 3           # Maximum 3 paper positions at once
COOLDOWN_MINUTES = 5                 # 5 minutes cooldown between trades

# ==================== EDGE THRESHOLDS ====================
INDEX_EDGE_THRESHOLD = 0.48          # NIFTY, BANKNIFTY options
COMMODITY_EDGE_THRESHOLD = 0.30      # GOLD, SILVER futures
OPTIONS_EDGE_THRESHOLD = 0.35        # Commodity options

# ==================== BANK NIFTY SPECIFIC ====================
BANKNIFTY_LIVE_THRESHOLD = 0.45      # Lower threshold for BANKNIFTY

# ==================== CAPITAL ====================
PAPER_STARTING_CAPITAL = 100000      # ₹1,00,000 starting paper capital