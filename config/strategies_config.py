# config/strategies_config.py

STRATEGY_CONFIG = {
    "expiry_day_lottery": {
        "enabled": True,
        "capital_allocation": 0.10,  # 10% of capital
        "max_trades_per_month": 4,   # Only 4 expiry days per month
        "conditions": {
            "min_vix": 18,
            "max_vix": 35,
            "time_window": ["10:30", "11:00"],
            "instruments": ["BANKNIFTY", "NIFTY"]
        },
        "risk_management": {
            "stop_loss": 0.15,  # 15%
            "target": 0.40,     # 40%
            "position_sizing": "kelly_75"  # 75% of kelly criterion
        }
    },
    
    "monthly_rollover": {
        "enabled": True,
        "capital_allocation": 0.25,  # 25% of capital
        "max_positions": 2,
        "conditions": {
            "days_to_expiry": [7, 10],
            "iv_rank_range": [30, 70],
            "instruments": ["NIFTY"]
        },
        "risk_management": {
            "stop_loss": 2.0,  # 200% of credit
            "target": 0.5,     # 50% of credit
            "adjust_at_delta": 0.21
        }
    },
    
    "monday_gap_fill": {
        "enabled": True,
        "capital_allocation": 0.05,  # 5% of capital
        "conditions": {
            "min_gap_percentage": 0.5,
            "max_gap_percentage": 3.0,
            "time_window": ["9:15", "9:45"]
        },
        "risk_management": {
            "stop_loss": "gap + 0.2%",
            "target": "70% gap fill",
            "expiry": "weekly"  # Use weekly options
        }
    },
    
    "closing_bell": {
        "enabled": True,
        "capital_allocation": 0.03,  # 3% of capital
        "conditions": {
            "time_window": ["15:20", "15:25"],
            "min_fii_flow": 100,  # Crores
            "instruments": ["NIFTY"]
        },
        "risk_management": {
            "stop_loss": 0.10,  # 10%
            "target": 0.25,     # 25%
            "holding_period": "5-9 minutes"
        }
    }
}

# Risk management rules
RISK_RULES = {
    "daily_loss_limit": 0.03,      # 3% daily
    "weekly_loss_limit": 0.08,     # 8% weekly
    "monthly_loss_limit": 0.15,    # 15% monthly
    "max_drawdown": 0.20,          # 20% max drawdown
    "position_correlation_limit": 0.7,
    "sector_exposure_limit": 0.3,  # 30% per sector
    "instrument_concentration": {
        "NIFTY": 0.4,      # Max 40% in NIFTY
        "BANKNIFTY": 0.3,  # Max 30% in BANKNIFTY
        "STOCKS": 0.3      # Max 30% in stocks
    }
}

# Performance tracking
PERFORMANCE_GOALS = {
    "monthly_return_target": 0.05,      # 5% monthly
    "sharpe_ratio_target": 1.5,
    "win_rate_target": 0.60,            # 60% win rate
    "profit_factor_target": 1.8,
    "max_consecutive_losses": 5,
    "recovery_period_target": 7         # Days to recover from drawdown
}