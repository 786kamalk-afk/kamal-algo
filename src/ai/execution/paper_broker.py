from datetime import datetime


class PaperPosition:

    def __init__(self, payload):

        self.payload = payload

        self.symbol = payload.get("symbol")
        self.direction = payload.get("direction", "BUY")

        self.quantity = (
            payload.get("qty")
            or payload.get("quantity")
            or payload.get("lot_size")
            or 1
        )

        self.entry_price = (
            payload.get("entry")
            or payload.get("entry_price")
            or payload.get("price")
            or 0
        )

        self.stop_loss = payload.get("stop_loss") or payload.get("stop")
        self.target = payload.get("target") or payload.get("target_price")

        self.state = "OPEN"

        self.entry_time = datetime.now().isoformat()
        self.exit_time = None

        self.exit_price = None
        self.pnl_amount = 0


class PaperBroker:

    def __init__(self):

        self.positions = []
        self.closed_positions = []

    # =====================================================
    # PLACE ORDER
    # =====================================================

    def place_order(self, order):

        try:

            qty = (
                order.get("qty")
                or order.get("quantity")
                or order.get("lot_size")
                or 1
            )

            try:
                qty = int(qty)
            except:
                qty = 1

            if qty <= 0:
                qty = 1

            order["qty"] = qty

            position = PaperPosition(order)

            self.positions.append(position)

            print("\n📄 PAPER ORDER EXECUTED")
            print(f"   Symbol: {position.symbol}")
            print(f"   Direction: {position.direction}")
            print(f"   Qty: {position.quantity}")
            print(f"   Entry: {position.entry_price}")

            return {
                "status": "FILLED",
                "symbol": position.symbol,
                "qty": position.quantity,
                "price": position.entry_price
            }

        except Exception as e:

            print(f"❌ PaperBroker error: {e}")

            return None

    # =====================================================
    # GET OPEN POSITIONS
    # =====================================================

    def get_positions(self):

        return self.positions

    # =====================================================
    # UPDATE POSITIONS WITH LTP
    # =====================================================

    def update_positions(self, ltp_map):

        for pos in self.positions:

            if pos.state != "OPEN":
                continue

            symbol = pos.symbol

            if symbol not in ltp_map:
                continue

            ltp = ltp_map[symbol]

            # =========================
            # STOP LOSS HIT
            # =========================

            if pos.stop_loss:

                if pos.direction == "BUY" and ltp <= pos.stop_loss:
                    self._close_position(pos, pos.stop_loss)

                elif pos.direction == "SELL" and ltp >= pos.stop_loss:
                    self._close_position(pos, pos.stop_loss)

            # =========================
            # TARGET HIT
            # =========================

            if pos.target:

                if pos.direction == "BUY" and ltp >= pos.target:
                    self._close_position(pos, pos.target)

                elif pos.direction == "SELL" and ltp <= pos.target:
                    self._close_position(pos, pos.target)

    # =====================================================
    # CLOSE POSITION
    # =====================================================

    def _close_position(self, pos, price):

        pos.state = "CLOSED"

        pos.exit_price = price
        pos.exit_time = datetime.now().isoformat()

        if pos.direction == "BUY":
            pos.pnl_amount = (price - pos.entry_price) * pos.quantity
        else:
            pos.pnl_amount = (pos.entry_price - price) * pos.quantity

        print("\n💰 PAPER POSITION CLOSED")
        print(f"   Symbol: {pos.symbol}")
        print(f"   Exit: {price}")
        print(f"   PnL: ₹{pos.pnl_amount:.2f}")

        self.closed_positions.append(pos)

    # =====================================================
    # CLOSED POSITIONS
    # =====================================================

    def get_closed_positions(self):

        return self.closed_positions

    # =====================================================
    # CLEAR CLOSED POSITIONS
    # =====================================================

    def clear_closed_positions(self):

        self.closed_positions = []

    # =====================================================
    # SNAPSHOT (FOR DEBUG / UI)
    # =====================================================

    def snapshot(self):

        return {
            "open_positions": len([p for p in self.positions if p.state == "OPEN"]),
            "closed_positions": len(self.closed_positions)
        }