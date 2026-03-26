"""
KOTAK NEO - AUTO TEST SCRIPT
✅ Auto login with TOTP
✅ Auto WebSocket connection
✅ Auto subscribe
✅ Live ticks display
"""

import requests
import websocket
import json
import time
import threading

# ============================
# CONFIG
# ============================
CONSUMER_KEY = "ae84bc33-0bbb-4a7c-99bf-dbb9524e629d"
MOBILE = "+919891982336"
UCC = "Y98LA"
MPIN = "233698"

LOGIN_URL = "https://mis.kotaksecurities.com/login/1.0/tradeApiLogin"
VALIDATE_URL = "https://mis.kotaksecurities.com/login/1.0/tradeApiValidate"

# NIFTY future token (ye fixed hai)
NIFTY_TOKEN = "51714"

print("\n" + "="*70)
print("🚀 KOTAK NEO - AUTO TEST SCRIPT")
print("="*70)

# ============================
# STEP 1: GET TOTP
# ============================
totp = input("\n🔐 Enter TOTP: ")

# ============================
# STEP 2: LOGIN
# ============================
print("\n📡 Step 1: tradeApiLogin")
login_payload = {
    "mobileNumber": MOBILE,
    "ucc": UCC,
    "totp": totp
}
headers = {
    "Authorization": CONSUMER_KEY,
    "neo-fin-key": "neotradeapi",
    "Content-Type": "application/json"
}

session = requests.Session()
resp = session.post(LOGIN_URL, json=login_payload, headers=headers)

if resp.status_code != 200:
    print(f"❌ Login failed: {resp.text}")
    exit()

data = resp.json()
view_token = data['data']['token']
view_sid = data['data']['sid']
print(f"✅ View token: {view_token[:30]}...")
print(f"✅ View SID: {view_sid}")

# ============================
# STEP 3: VALIDATE
# ============================
print("\n📡 Step 2: tradeApiValidate")
validate_payload = {"mpin": MPIN}
validate_headers = {
    "Authorization": CONSUMER_KEY,
    "neo-fin-key": "neotradeapi",
    "Content-Type": "application/json",
    "sid": view_sid,
    "Auth": view_token
}

resp = session.post(VALIDATE_URL, json=validate_payload, headers=validate_headers)

if resp.status_code != 200:
    print(f"❌ Validate failed: {resp.text}")
    exit()

data = resp.json()
auth_token = data['data']['token']
sid = data['data']['sid']
base_url = data['data']['baseUrl'].replace('https://', '')

print(f"\n✅ LOGIN SUCCESSFUL!")
print(f"   Auth Token: {auth_token[:30]}...")
print(f"   SID: {sid}")
print(f"   Base URL: {base_url}")

# ============================
# STEP 4: WEBSOCKET TEST
# ============================
print("\n" + "="*70)
print("🔌 WEBSOCKET CONNECTION TEST")
print("="*70)

class WebSocketTest:
    def __init__(self):
        self.authenticated = False
        self.ticks = 0
        self.start_time = time.time()
    
    def on_open(self, ws):
        print("\n🔌 WebSocket connected")
        # Send auth as RAW STRING
        auth_str = f'{{type:cn,Authorization:{auth_token},Sid:{sid},src:WEB}}'
        ws.send(auth_str)
        print("📤 Auth sent")
    
    def on_message(self, ws, message):
        try:
            data = json.loads(message)
            print(f"\n📩 RAW: {data}")
            
            # Authentication success
            if data.get('type') == 'cn' and data.get('msg') == 'connected':
                print("\n✅✅✅ WEBSOCKET AUTHENTICATED! ✅✅✅")
                self.authenticated = True
                
                # Subscribe to NIFTY
                subscribe_str = f"nse_fo|{NIFTY_TOKEN}"
                print(f"\n📤 Subscribing: {subscribe_str}")
                ws.send(subscribe_str)
            
            # Market data received
            elif 'd' in data and isinstance(data['d'], list):
                self.ticks += len(data['d'])
                elapsed = time.time() - self.start_time
                print(f"\n📊 RECEIVED {len(data['d'])} TICKS! (Total: {self.ticks} in {elapsed:.1f}s)")
                for tick in data['d']:
                    token = tick.get('tk', '?')
                    ltp = tick.get('lp', '?')
                    print(f"   → Token: {token}, LTP: {ltp}")
            
            # Subscription confirmation
            elif data.get('type') == 'subscribed':
                print(f"\n✅ Subscription confirmed")
            
        except Exception as e:
            print(f"❌ Error: {e}")
    
    def on_error(self, ws, error):
        print(f"❌ WebSocket error: {error}")
    
    def on_close(self, ws, code, msg):
        print(f"\n🔌 WebSocket closed: {msg}")
        print(f"\n📊 FINAL STATS: {self.ticks} ticks received")

# Create test instance
test = WebSocketTest()

# Connect WebSocket
ws_url = f"wss://{base_url}/realtime"
print(f"\n📡 Connecting to: {ws_url}")

ws = websocket.WebSocketApp(
    ws_url,
    on_open=test.on_open,
    on_message=test.on_message,
    on_error=test.on_error,
    on_close=test.on_close
)

# Run in thread
wst = threading.Thread(target=ws.run_forever)
wst.daemon = True
wst.start()

# ============================
# STEP 5: WAIT AND MONITOR
# ============================
print("\n" + "="*70)
print("⏳ WAITING FOR MARKET DATA (30 seconds)")
print("="*70)

try:
    for i in range(30):
        time.sleep(1)
        if test.authenticated:
            status = "✅ AUTHENTICATED" if test.authenticated else "⏳ CONNECTING"
            print(f"   {i+1}/30s | {status} | Ticks: {test.ticks}")
        else:
            print(f"   {i+1}/30s | ⏳ Waiting for auth...")
except KeyboardInterrupt:
    print("\n\n⚠️ Interrupted by user")

# Close connection
ws.close()

# ============================
# FINAL RESULT
# ============================
print("\n" + "="*70)
print("📊 FINAL TEST RESULT")
print("="*70)

if test.authenticated:
    print("✅✅✅ WEBSOCKET AUTHENTICATION: SUCCESS")
else:
    print("❌❌❌ WEBSOCKET AUTHENTICATION: FAILED")

if test.ticks > 0:
    print(f"✅✅✅ MARKET DATA: RECEIVED ({test.ticks} ticks)")
else:
    print("❌❌❌ MARKET DATA: NONE RECEIVED")

print("\n" + "="*70)