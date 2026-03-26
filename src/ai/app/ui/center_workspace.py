from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QTextEdit
from ai.app.ui.state_mapper import UIStateMapper


class CenterWorkspace(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)

        self.decision = QLabel("Decision: --")
        self.confidence = QLabel("Confidence: --")
        self.mode = QLabel("Mode: --")
        self.risk = QLabel("Risk: --")
        self.strategy = QLabel("Strategy: --")

        self.reason = QTextEdit()
        self.reason.setReadOnly(True)

        layout.addWidget(self.decision)
        layout.addWidget(self.confidence)
        layout.addWidget(self.mode)
        layout.addWidget(self.risk)
        layout.addWidget(self.strategy)
        layout.addWidget(self.reason)

    def update_state(self, raw_state):
        ui = UIStateMapper.map(raw_state)

        self.decision.setText(f"Decision: {ui.get('decision')}")
        self.confidence.setText(f"Confidence: {ui.get('confidence')}%")
        self.mode.setText(f"Mode: {ui.get('mode')}")
        self.risk.setText(f"Risk: {ui.get('risk')}")
        self.strategy.setText(f"Strategy: {ui.get('strategy')}")
        self.reason.setText(ui.get("reason", ""))
