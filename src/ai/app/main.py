import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QHBoxLayout
from app.wiring import create_app
from ai.intelligence.ui.widgets.trade_card import TradeCard
from ai.intelligence.ui.widgets.copilot_chat import CopilotChat

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SHARPE AI TERMINAL")
        self.resize(1400, 800)

        self.state, self.ctrl = create_app()

        root = QWidget()
        layout = QHBoxLayout(root)

        self.trade_card = TradeCard(on_execute=self._execute)
        self.copilot = CopilotChat(on_query=self._ask_ai)

        layout.addWidget(self.trade_card, 3)
        layout.addWidget(self.copilot, 2)

        self.setCentralWidget(root)

    def _execute(self, trade):
        from ai.intelligence.ui.widgets.trade_confirm_dialog import TradeConfirmDialog
        dlg = TradeConfirmDialog(trade, self)
        if dlg.exec_():
            self.ctrl.confirm_trade(trade)

    def _ask_ai(self, text):
        # route to Groq / ChatGPT later
        return f"[AI] {text}\n→ Edge valid? Check Greeks, regime, expiry."

if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = MainWindow()
    w.show()
    sys.exit(app.exec_())
