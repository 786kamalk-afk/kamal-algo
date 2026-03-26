from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QTextEdit

class RightCopilot(QWidget):
    def __init__(self, orchestrator=None):  # ✅ orchestrator parameter add kiya
        super().__init__()
        self.orchestrator = orchestrator
        self._build()

    def _build(self):
        layout = QVBoxLayout()
        
        title = QLabel("🤖 AI Copilot")
        title.setStyleSheet("font-weight: bold; font-size: 14px; color: white;")
        layout.addWidget(title)
        
        self.chat_box = QTextEdit()
        self.chat_box.setPlaceholderText("AI suggestions will appear here...")
        self.chat_box.setReadOnly(True)
        layout.addWidget(self.chat_box)
        
        self.setLayout(layout)