import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QVBoxLayout, QLabel, QPushButton, QTextEdit
)

from ai.app.ui_orchestrator import UIOrchestrator


class TradingTerminal(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SHARP AI Trading Terminal")
        self.resize(1400, 800)

        self.orchestrator = UIOrchestrator()
        self._build_ui()

    def _build_ui(self):
        central = QWidget()
        layout = QVBoxLayout()

        self.market_lbl = QLabel("Market Snapshot")
        self.trade_box = QTextEdit()
        self.trade_box.setReadOnly(True)

        btn_scan = QPushButton("Run AI Scan")
        btn_explain = QPushButton("Groq Explain")
        btn_execute = QPushButton("Execute (Paper)")

        btn_scan.clicked.connect(self.run_scan)
        btn_explain.clicked.connect(self.run_explain)
        btn_execute.clicked.connect(self.run_execute)

        layout.addWidget(self.market_lbl)
        layout.addWidget(btn_scan)
        layout.addWidget(self.trade_box)
        layout.addWidget(btn_explain)
        layout.addWidget(btn_execute)

        central.setLayout(layout)
        self.setCentralWidget(central)

    def run_scan(self):
        result = self.orchestrator.evaluate_trade()
        self.trade_box.setText(str(result))

    def run_explain(self):
        explain = self.orchestrator.explain_trade_live()
        self.trade_box.append("\n--- GROQ ---\n" + explain)

    def run_execute(self):
        res = self.orchestrator.execute_trade(trader_confirmed=True)
        self.trade_box.append("\n--- EXECUTION ---\n" + str(res))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = TradingTerminal()
    win.show()
    sys.exit(app.exec_())
