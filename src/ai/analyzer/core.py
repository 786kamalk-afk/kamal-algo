import torch
import torch.nn as nn
import torch.optim as optim
import pandas as pd
import math
import random

# -*- coding: utf-8 -*-
"""
src/analyzer/core.py
Main IPO analyzer engine
"""
import numpy as np
from typing import Dict, List, Tuple
from datetime import datetime
import logging
from src\1 import IPOAnalysis, Recommendation
from src\1 import IPOMarketDataFetcher
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

logger = logging.getLogger(__name__)

class IPOAnalyzer:
    """Main IPO analysis engine"""
    
    def __init__(self, db_path: str = 'data/database/ipo_database.db'):
        self.fetcher = IPOMarketDataFetcher()
        # ... rest of the IPOAnalyzer class code (lines 662-1050 approx)
        # (calculate scores, generate reports, etc.)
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
