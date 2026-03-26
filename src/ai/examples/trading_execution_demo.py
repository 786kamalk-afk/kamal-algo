import torch
import torch.nn as nn
import torch.optim as optim
import math
import random

# -*- coding: utf-8 -*-
"""
Demo of complete trading execution system
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent / "src"))

from ai.fusion_engine import (
    EnhancedDecisionFuser, 
    ModelSignal, 
    ModelSource, 
    SignalType,
    TechnicalLevelsCalculator,
    TradingEngine
)

def demo_trading_execution():
    print("🚀 Trading Execution System Demo")
    print("=" * 60)
    
    # Create sample market data
    np.random.seed(42)
    dates = pd.date_range('2024-01-01', periods=100, freq='D')
    
    market_data = pd.DataFrame({
        'open': 100 + np.random.randn(100) * 2,
        'high': 102 + np.random.randn(100) * 2,
        'low': 98 + np.random.randn(100) * 2,
        'close': 100 + np.cumsum(np.random.randn(100) * 0.5),
        'volume': np.random.randint(1000000, 10000000, 100)
    }, index=dates)
    
    # Initialize components
    fuser = EnhancedDecisionFuser()
    technical_calc = TechnicalLevelsCalculator()
    trading_engine = TradingEngine()
    
    print("\n1. Calculating Technical Levels...")
    levels = technical_calc.identify_key_levels(market_data, "AAPL")
    
    print(f"   Current Price: ${levels['current_price']:.2f}")
    print(f"   Nearest Support: ${levels.get('nearest_support', 'N/A')}")
    print(f"   Nearest Resistance: ${levels.get('nearest_resistance', 'N/A')}")
    
    print("\n2. Registering Model Signals...")
    
    # LSTM Signal
    lstm_signal = ModelSignal(
        source=ModelSource.LSTM_EQUITY,
        signal=SignalType.STRONG_BUY,
        confidence=0.85,
        price_target=110.50,
        stop_loss=98.00,
        reasoning="LSTM predicts strong bullish momentum"
    )
    
    # GROQ Signal
    groq_signal = ModelSignal(
        source=ModelSource.GROQ_LLM,
        signal=SignalType.BUY,
        confidence=0.78,
        price_target=108.75,
        reasoning="Technical analysis shows bullish pattern with RSI oversold"
    )
    
    # Register signals
    fuser.register_signal(lstm_signal, market_data)
    fuser.register_signal(groq_signal, market_data)
    
    print("\n3. Fusing Decisions with Trading Context...")
    fused_decision = fuser.fuse_with_trading_context(
        symbol="AAPL",
        market_data=market_data,
        additional_context={'market_regime': 'bull'}
    )
    
    print(f"   Final Decision: {fused_decision.final_signal.value}")
    print(f"   Confidence: {fused_decision.confidence:.0%}")
    print(f"   Execution Priority: {fused_decision.execution_priority}/10")
    
    if fused_decision.trading_signal:
        ts = fused_decision.trading_signal
        print("\n4. Generated Trading Signal:")
        print(f"   Action: {ts.action.value}")
        print(f"   Entry Price: ${ts.entry_price:.2f}")
        print(f"   Stop Loss: ${ts.stop_loss:.2f}")
        print(f"   Take Profit: ${ts.take_profit:.2f}")
        print(f"   Risk:Reward Ratio: {ts.risk_reward_ratio:.2f}")
        print(f"   Position Size: {ts.position_size_pct:.1f}%")
    
    print("\n5. Portfolio Performance:")
    summary = trading_engine.get_trading_summary()
    print(f"   Current Capital: ${summary['capital']['current']:.2f}")
    print(f"   Total P&L: ${summary['capital']['total_pnl']:.2f}")
    print(f"   Active Positions: {summary['positions']['active']}")
    
    print("\n" + "=" * 60)
    print("✅ Trading Execution Demo Complete!")
    print("=" * 60)

if __name__ == "__main__":
    demo_trading_execution()
def analyze(self, data):
        """
        Analyze market data and return AI-generated trading signal.
        Uses linear regression slope on price trend.
        """
        import numpy as np
        closes = np.array(data.get("close", [0]))
        if len(closes) < 2:
            return {"signal": "HOLD", "confidence": 50}
        slope = np.polyfit(range(len(closes)), closes, 1)[0]
        signal = "BUY" if slope > 0 else "SELL" if slope < 0 else "HOLD"
        confidence = min(100, abs(slope) * 100)
        return {"signal": signal, "confidence": round(confidence, 2)}

def predict(self, x):
        """
        Run prediction using LSTM model.
        """
        self.eval()
        import torch
        with torch.no_grad():
            return self.model(x)

def calculate_risk(self, capital, exposure):
        """
        Adaptive risk calculation.
        """
        import numpy as np
        base_risk = 0.02 * capital
        return round(base_risk * (1 + np.tanh(exposure / 100)), 2)
