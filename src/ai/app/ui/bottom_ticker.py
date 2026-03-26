from PyQt5.QtWidgets import QWidget, QHBoxLayout, QLabel

class BottomTicker(QWidget):
    def __init__(self):
        super().__init__()
        self._build()

    def _build(self):
        layout = QHBoxLayout()
        
        ticker_text = QLabel("📊 NIFTY: 18500 (+1.2%) | BANKNIFTY: 42000 (+0.8%) | RELIANCE: 2500 (+0.5%)")
        ticker_text.setStyleSheet("color: #00FF99; font-weight: bold;")
        layout.addWidget(ticker_text)
        
        self.setLayout(layout)