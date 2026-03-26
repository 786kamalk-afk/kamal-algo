from datetime import datetime
from collections import defaultdict

class TradeLedger:
    """
    Canonical ledger for PAPER trades.
    Append-only. No execution here.
    """

    def __init__(self):
        self.trades = []              # list of trade records
        self.equity_curve = []        # (ts, equity)
        self.stats = defaultdict(float)
        self._equity = 0.0

    # -----------------------------
    # RECORDS
    # -----------------------------
    def record_open(self, payload, entry_price):
        rec = {
            "id": len(self.trades) + 1,
            "instrument_type": payload["instrument_type"],
            "symbol": payload["symbol"],
            "expiry": payload.get("expiry"),
            "structure": payload.get("structure"),
            "confidence": payload.get("confidence"),
            "meta": payload.get("meta"),
            "entry_price": entry_price,
            "exit_price": None,
            "qty": payload["meta"]["qty"],
            "opened_at": datetime.now().isoformat(),
            "closed_at": None,
            "pnl": 0.0,
            "exit_reason": None
        }
        self.trades.append(rec)
        return rec["id"]

    def record_close(self, trade_id, exit_price, exit_reason):
        rec = self._get(trade_id)
        rec["exit_price"] = exit_price
        rec["closed_at"] = datetime.now().isoformat()
        rec["exit_reason"] = exit_reason

        # BUY-only PnL (current phase)
        rec["pnl"] = (exit_price - rec["entry_price"]) * rec["qty"]

        self._equity += rec["pnl"]
        self.equity_curve.append((datetime.now().isoformat(), self._equity))

        self._update_stats(rec["pnl"])
        return rec

    # -----------------------------
    # STATS
    # -----------------------------
    def _update_stats(self, pnl):
        self.stats["trades"] += 1
        self.stats["wins"] += 1 if pnl > 0 else 0
        self.stats["losses"] += 1 if pnl <= 0 else 0
        self.stats["net_pnl"] += pnl
        self.stats["win_rate"] = (
            self.stats["wins"] / max(1, self.stats["trades"])
        )

    # -----------------------------
    # HELPERS
    # -----------------------------
    def _get(self, trade_id):
        for t in self.trades:
            if t["id"] == trade_id:
                return t
        raise ValueError("Trade not found")

    def snapshot(self):
        return {
            "trades": len(self.trades),
            "net_pnl": round(self.stats["net_pnl"], 2),
            "win_rate": round(self.stats["win_rate"] * 100, 2),
            "equity": round(self._equity, 2)
        }
