from dataclasses import dataclass, asdict
from typing import Dict, List, Optional
from datetime import datetime
import json
import os


@dataclass
class TradeMemoryRecord:
    trade_id: str
    symbol: str
    date: str

    # Planning context
    planned_bias: str
    planned_structure: str
    planned_strikes: List[int]

    # Entry context
    entry_time: str
    entry_price: float
    structure_taken: str
    strikes_taken: List[int]

    # Live intelligence
    chart_state: Dict
    expiry_phase: str
    orchestrator_verdict: str

    # Exit context
    exit_time: str
    exit_reason: str            # TARGET / SL / TIME / MANUAL
    pnl: float

    # Learning
    expectation_correct: bool
    mistake_tag: Optional[str]  # FOMO / EARLY_ENTRY / OVERHOLD / NONE
    lesson: str

    timestamp: str


class TradeMemoryEngine:
    """
    Stores & learns from every trade.
    This is how experience compounds.
    """

    def __init__(self, storage_path: str = "trade_memory"):
        self.storage_path = storage_path
        os.makedirs(self.storage_path, exist_ok=True)

    def save_trade(self, record: TradeMemoryRecord):
        file_path = os.path.join(
            self.storage_path, f"{record.trade_id}.json"
        )
        with open(file_path, "w") as f:
            json.dump(asdict(record), f, indent=2)

    def analyze_day(self) -> Dict:
        """
        End-of-day learning summary.
        """
        files = os.listdir(self.storage_path)
        total = len(files)
        wins = 0
        mistakes = {}

        for file in files:
            with open(os.path.join(self.storage_path, file)) as f:
                data = json.load(f)

            if data["pnl"] > 0:
                wins += 1

            tag = data.get("mistake_tag")
            if tag and tag != "NONE":
                mistakes[tag] = mistakes.get(tag, 0) + 1

        return {
            "total_trades": total,
            "win_rate": (wins / total) if total else 0,
            "mistake_distribution": mistakes,
            "learning_note": self._generate_learning_note(mistakes)
        }

    def _generate_learning_note(self, mistakes: Dict) -> str:
        if not mistakes:
            return "Discipline followed. Continue same approach."

        worst = max(mistakes, key=mistakes.get)
        return f"Most frequent issue today: {worst}. Avoid tomorrow."
