from typing import Dict


class StrategyRouter:
    """
    Routes strategy decisions to appropriate execution
    """

    def convert_strategy(self, strategy: Dict) -> Dict:
        """Convert strategy to execution format"""

        # Map to your existing execution payload
        return {
            "source": "strategy_engine",
            "strategy_type": strategy["type"],
            "strategy_name": strategy["name"],
            "instrument": strategy["instrument"],
            "action": strategy["action"],
            "strikes": strategy.get("strikes", {}),
            "confidence": strategy.get("confidence", 50),
            "reasoning": strategy.get("reasoning", []),
            "risk_parameters": {
                "stop_loss": strategy.get("stop_loss"),
                "target": strategy.get("target"),
                "position_size": strategy.get("position_size", {})
            },
            "timing": {
                "entry": strategy.get("entry_time"),
                "exit": strategy.get("exit_time")
            }
        }
