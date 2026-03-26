from PyQt5.QtWidgets import QWidget, QPushButton, QHBoxLayout


class TopBar(QWidget):
    def __init__(self, orchestrator):
        super().__init__()
        self.orchestrator = orchestrator

        layout = QHBoxLayout(self)

        self.scan_button = QPushButton("Run AI Scan")
        self.scan_button.clicked.connect(self.run_scan)

        layout.addWidget(self.scan_button)

    def run_scan(self):
        self.orchestrator.run_manual_scan()
