from dataclasses import dataclass, field

@dataclass
class AppState:
    mode: str = "SILENT"
    last_trade: dict | None = None
    scan_on: bool = True
    copilot_model: str = "GROQ"   # or CHATGPT
    logs: list = field(default_factory=list)
