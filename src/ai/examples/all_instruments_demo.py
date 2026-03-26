import torch
import torch.nn as nn
import torch.optim as optim
import math
import random

# -*- coding: utf-8 -*-
"""
Demo for all instrument types: Equity, Commodity, F&O, Options, Currency
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent / "src"))

from ai.fusion_engine.instrument_fuser import InstrumentSpecificFuser, InstrumentType
from ai.fusion_engine.commodity_fno_adapter import CommodityFNOAdapter
from ai.lstm_models.instrument_specific_lstm import InstrumentSpecificLSTM
from typing import Any, Dict, List, Optional, Tuple, Union

def generate_sample_data(instrument_type: str, symbol: str) -> pd.DataFrame:
    """Generate sample market data for different instruments"""
    np.random.seed(42)
    dates = pd.date_range('2024-01-01', periods=100, freq='D')
    
    if instrument_type == 'commodity':
        # Commodity data (higher volatility)
        base_price = 50000 if 'GOLD' in symbol else 75000
        returns = np.random.normal(0.0005, 0.025, 100)  # Higher volatility
    elif instrument_type == 'options':
        # Options data (higher volatility, includes Greeks)
        base_price = 150
        returns = np.random.normal(0.001, 0.03, 100)
    elif instrument_type == 'futures':
        # Futures data (similar to equity but with expiry)
        base_price = 18000
        returns = np.random.normal(0.0003, 0.02, 100)
    elif instrument_type == 'currency':
        # Forex data (lower volatility, continuous trading)
        base_price = 82.5
        returns = np.random.normal(0.0001, 0.015, 100)
    else:  # equity
        base_price = 100
        returns = np.random.normal(0.0002, 0.018, 100)
    
    prices = base_price * np.exp(np.cumsum(returns))
    
    df = pd.DataFrame({
        'open': prices * (1 + np.random.normal(0, 0.001, 100)),
        'high': prices * (1 + np.abs(np.random.normal(0.01, 0.005, 100))),
        'low': prices * (1 - np.abs(np.random.normal(0.01, 0.005, 100))),
        'close': prices,
        'volume': np.random.randint(100000, 10000000, 100)
    }, index=dates)
    
    # Add instrument-specific columns
    if instrument_type == 'options':
        df['iv'] = np.random.uniform(0.15, 0.35, 100)  # Implied volatility
        df['delta'] = np.random.uniform(-1, 1, 100)
        df['gamma'] = np.random.uniform(0, 0.1, 100)
        df['theta'] = np.random.uniform(-0.1, 0, 100)
    
    elif instrument_type == 'futures':
        # Add basis if needed
        df['basis'] = np.random.normal(0, 0.005, 100)
    
    return df

def demo_all_instruments():
    print("🎯 All Instruments Trading System Demo")
    print("=" * 70)
    
    # Initialize components
    instrument_fuser = InstrumentSpecificFuser()
    commodity_adapter = CommodityFNOAdapter()
    lstm_predictor = InstrumentSpecificLSTM()
    
    test_cases = [
        ("RELIANCE", "equity", "Equity Stock"),
        ("GOLD_DEC24", "commodity", "Gold Commodity"),
        ("NIFTY18500CE", "options", "Nifty Call Option"),
        ("BANKNIFTY_FUT", "futures", "Bank Nifty Futures"),
        ("USDINR", "currency", "USD/INR Forex"),
        ("NIFTY50", "index", "Nifty 50 Index")
    ]
    
    for symbol, instrument_type, description in test_cases:
        print(f"\n📊 {description} ({symbol}):")
        print("-" * 50)
        
        # Generate sample data
        market_data = generate_sample_data(instrument_type, symbol)
        
        # Detect instrument type
        detected_type = instrument_fuser.detect_instrument_type(symbol)
        print(f"   Detected: {detected_type.value}")
        
        # Get risk profile
        risk_profile = instrument_fuser.get_instrument_risk_profile(symbol)
        print(f"   Risk Level: {risk_profile['risk_level']}")
        print(f"   Max Allocation: {risk_profile['recommended_max_allocation']}%")
        
        # Generate sample signals
        sample_signals = [
            {
                'source': 'lstm_equity',
                'signal': 'BUY',
                'confidence': 0.75,
                'price_target': market_data['close'].iloc[-1] * 1.05,
                'stop_loss': market_data['close'].iloc[-1] * 0.97
            },
            {
                'source': 'groq_llm',
                'signal': 'STRONG_BUY',
                'confidence': 0.82,
                'reasoning': 'Bullish pattern identified'
            }
        ]
        
        # Fuse with instrument-specific logic
        fused_decision = instrument_fuser.fuse_for_instrument(
            symbol=symbol,
            market_data=market_data,
            signals=sample_signals,
            additional_context={'market_regime': 'normal'}
        )
        
        print(f"   Decision: {fused_decision.get('final_signal', 'HOLD')}")
        print(f"   Confidence: {fused_decision.get('confidence', 0):.0%}")
        
        if 'recommended_position_size' in fused_decision:
            print(f"   Position Size: {fused_decision['recommended_position_size']:.1f}%")
        
        if 'stop_loss' in fused_decision and 'entry_price' in fused_decision:
            stop_pct = abs(fused_decision['stop_loss'] - fused_decision['entry_price']) / fused_decision['entry_price'] * 100
            print(f"   Stop Loss: {stop_pct:.1f}%")
        
        # Show instrument-specific adjustments
        if 'instrument_type' in fused_decision:
            print(f"   Instrument Adjustments Applied: ✓")
        
        # Show any special considerations
        special_keys = ['expiry_status', 'rollover_recommended', 'economic_events', 'greeks']
        for key in special_keys:
            if key in fused_decision:
                print(f"   {key.replace('_', ' ').title()}: {fused_decision[key]}")
    
    print("\n" + "=" * 70)
    print("✅ All Instruments Demo Complete!")
    print("=" * 70)
    
    # Show summary
    print("\n📈 Instrument Comparison Summary:")
    print("-" * 40)
    print(f"{'Instrument':<15} {'Risk Level':<12} {'Max Position':<12}")
    print("-" * 40)
    
    for symbol, _, description in test_cases:
        risk_profile = instrument_fuser.get_instrument_risk_profile(symbol)
        print(f"{description:<15} {risk_profile['risk_level']:<12} "
              f"{risk_profile['recommended_max_allocation']:<10}%")

if __name__ == "__main__":
    demo_all_instruments()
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
