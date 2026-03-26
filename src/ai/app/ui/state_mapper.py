class UIStateMapper:
    @staticmethod
    def map(state: dict) -> dict:
        if not isinstance(state, dict):
            return {}

        return {
            "decision": state.get("decision", state.get("status", "UNKNOWN")),
            "confidence": round(state.get("confidence", 0) * 100, 2),
            "edge": state.get("edge", 0),
            "mode": state.get("silence_mode", "UNKNOWN"),
            "risk": state.get("risk_exposure", 0),
            "strategy": state.get("strategy", "N/A"),
            "reason": state.get("explanation", state.get("reason", "No explanation")),
        }
