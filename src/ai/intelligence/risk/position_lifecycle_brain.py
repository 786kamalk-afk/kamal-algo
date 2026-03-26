"""
POSITION LIFECYCLE BRAIN
Manage already OPEN positions
"""

from typing import Dict, List
from datetime import datetime


class PositionLifecycleBrain:
    """
    POSITION LIFECYCLE BRAIN (v1.0)

    Role:
    - Manage already OPEN positions
    - Decide: HOLD / REDUCE / EXIT / ROLL / DO NOTHING
    - Uses market intent, time decay, PnL, expiry pressure

    This engine NEVER opens new positions.
    """

    VERSION = "1.0"

    def __init__(self):
        self.action = "DO_NOTHING"
        self.reasons: List[str] = []

    def evaluate(
        self,
        position: Dict,
        market_intent: str,
        intent_confidence: float,
        days_to_expiry: int,
        unrealized_pnl_pct: float,
        theta_state: str,
        iv_state: str,
        time_of_day: str,
    ) -> Dict:

        self.reasons.clear()
        self.action = "DO_NOTHING"

        # ------------------------------------------------
        # HARD CAPITAL PROTECTION
        # ------------------------------------------------
        if unrealized_pnl_pct <= -0.35:
            self.action = "EXIT"
            self.reasons.append("Loss exceeded -35% (capital protection)")
            return self._response()

        # ------------------------------------------------
        # PROFIT PROTECTION
        # ------------------------------------------------
        if unrealized_pnl_pct >= 0.70:
            self.action = "REDUCE"
            self.reasons.append("70%+ profit captured (protect gains)")

        # ------------------------------------------------
        # MARKET INTENT CONFLICT
        # ------------------------------------------------
        if market_intent == "TAKE":
            self.action = "EXIT"
            self.reasons.append("Market intent turned TAKE")

        elif market_intent == "NEUTRAL" and intent_confidence < 0.50:
            self.action = "REDUCE"
            self.reasons.append("Intent unclear (reduce exposure)")

        # ------------------------------------------------
        # EXPIRY PRESSURE LOGIC
        # ------------------------------------------------
        if days_to_expiry <= 1:
            if unrealized_pnl_pct > 0.30:
                self.action = "EXIT"
                self.reasons.append("Expiry tomorrow + profit on table")
            else:
                self.action = "ROLL"
                self.reasons.append("Expiry tomorrow (roll position)")

        elif days_to_expiry <= 3:
            self.reasons.append("Near expiry (tight monitoring)")

        # ------------------------------------------------
        # THETA & IV INTERACTION
        # ------------------------------------------------
        if theta_state == "ACCELERATING" and iv_state == "COMPRESSING":
            if position.get("type") == "SELL":
                self.reasons.append("Theta acceleration favorable (hold seller)")
            else:
                self.action = "EXIT"
                self.reasons.append("Theta decay hurting buyer")

        if iv_state == "EXPANDING" and position.get("type") == "SELL":
            self.action = "REDUCE"
            self.reasons.append("IV expansion against seller")

        # ------------------------------------------------
        # TIME OF DAY DISCIPLINE
        # ------------------------------------------------
        if time_of_day == "OPEN":
            self.reasons.append("Opening volatility (avoid impulsive exits)")
        elif time_of_day == "LATE" and unrealized_pnl_pct > 0.25:
            self.action = "EXIT"
            self.reasons.append("Late session + profits booked")

        return self._response()

    def _response(self) -> Dict:
        return {
            "engine": "PositionLifecycleBrain",
            "version": self.VERSION,
            "recommended_action": self.action,
            "reasons": self.reasons
        }

    # 🆕 I-3: POSITION SIZE GOVERNOR (Capital-Protective)
    def position_size(self, capital: float, confidence: float) -> float:
        """Calculate position size based on confidence and capital"""
        base_risk = 0.01  # 1% base

        if confidence > 0.75:
            base_risk = 0.02  # 2% for high confidence
        elif confidence < 0.4:
            base_risk = 0.005  # 0.5% for low confidence

        return round(capital * base_risk, 2)


class PositionLifecycleEngine:
    def __init__(self, payload):
        self.payload = payload
        self.state = "CREATED"
        self.entry_price = None
        self.exit_price = None
        self.pnl = 0.0
        self.open_qty = payload["meta"]["qty"]
        self.created_at = datetime.now()
        self.logs = []

    # ------------------------
    # ENTRY
    # ------------------------
    def on_entry(self, fill_price):
        self.entry_price = fill_price
        self.state = "OPEN"
        self._log("ENTRY", fill_price)

    # ------------------------
    # LIVE UPDATE
    # ------------------------
    def on_tick(self, ltp):
        if self.state not in ("OPEN", "MANAGING", "PARTIAL_EXIT"):
            return

        self.pnl = (ltp - self.entry_price) * self.open_qty
        self.state = "MANAGING"

        # check SL / Target
        if self._hit_stop_loss(ltp):
            self.force_exit(ltp, reason="STOP_LOSS")

        elif self._hit_target(ltp):
            self.partial_exit(ltp)

    # ------------------------
    # PARTIAL EXIT
    # ------------------------
    def partial_exit(self, ltp):
        exit_qty = int(self.open_qty * 0.5)
        self.open_qty -= exit_qty
        self._log("PARTIAL_EXIT", ltp, qty=exit_qty)

        # trail SL to cost
        self.entry_price = self.entry_price
        self.state = "PARTIAL_EXIT"

    # ------------------------
    # FORCE EXIT
    # ------------------------
    def force_exit(self, ltp, reason="MANUAL"):
        self.exit_price = ltp
        self.pnl = (ltp - self.entry_price) * self.open_qty
        self.state = "CLOSED"
        self._log("EXIT", ltp, reason=reason)

    # ------------------------
    # RULES
    # ------------------------
    def _hit_stop_loss(self, ltp):
        sl = self.payload["risk"]["stop_loss"]["value"]
        return (self.entry_price - ltp) >= sl

    def _hit_target(self, ltp):
        tgt = self.payload["risk"]["target"]["value"]
        return (ltp - self.entry_price) >= tgt

    # ------------------------
    # LOGGING
    # ------------------------
    def _log(self, event, price, **kwargs):
        self.logs.append({
            "time": datetime.now().isoformat(),
            "event": event,
            "price": price,
            "open_qty": self.open_qty,
            **kwargs
        })