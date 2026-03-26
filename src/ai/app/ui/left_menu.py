from PyQt5.QtWidgets import QWidget, QVBoxLayout, QPushButton


class LeftMenu(QWidget):
    def __init__(self, main):
        super().__init__()
        self.main = main
        self._build()

    def _build(self):
        layout = QVBoxLayout()

        for name in ["HOME", "EDGE", "LIVE", "OPTIONS", "FUTURES", "LEARN"]:
            btn = QPushButton(name)
            btn.setFixedHeight(48)
            layout.addWidget(btn)

        layout.addStretch()
        self.setLayout(layout)
