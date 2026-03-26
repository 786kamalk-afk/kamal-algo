from PyQt5.QtWidgets import QMainWindow, QWidget, QVBoxLayout
from ai.app.ui.top_bar import TopBar
from ai.app.ui.center_workspace import CenterWorkspace
from ai.app.ui_orchestrator import UIOrchestrator


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("SHARP AI Trading Terminal")
        self.setGeometry(100, 100, 1200, 700)

        self.container = QWidget()
        self.layout = QVBoxLayout(self.container)

        self.center_workspace = CenterWorkspace()
        self.orchestrator = UIOrchestrator(self.center_workspace)

        self.top_bar = TopBar(self.orchestrator)

        self.layout.addWidget(self.top_bar)
        self.layout.addWidget(self.center_workspace)

        self.setCentralWidget(self.container)
