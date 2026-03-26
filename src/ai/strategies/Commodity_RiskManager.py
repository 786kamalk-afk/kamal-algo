class CommodityRiskManager:
    """
    Commodity specific risk management
    """
    
    COMMODITY_RISK_PARAMS = {
        "CRUDEOIL": {
            "daily_range_percent": 3.0,
            "margin_requirement": 75000,
            "lot_size": 100,
            "max_position_size": 5,
            "correlation_risk": ["BRENT", "WTI", "DOLLAR"]
        },
        "GOLD": {
            "daily_range_percent": 1.5,
            "margin_requirement": 120000,
            "lot_size": 1000,  # 1kg
            "max_position_size": 3,
            "correlation_risk": ["DOLLAR", "REAL_RATES", "SILVER"]
        },
        "SILVER": {
            "daily_range_percent": 2.5,
            "margin_requirement": 80000,
            "lot_size": 5000,  # 5kg
            "max_position_size": 5,
            "correlation_risk": ["GOLD", "DOLLAR", "INDUSTRIAL"]
        },
        "NATURALGAS": {
            "daily_range_percent": 5.0,  # Very volatile
            "margin_requirement": 50000,
            "lot_size": 1250,  # MMBtu
            "max_position_size": 3,
            "correlation_risk": ["WEATHER", "STORAGE"]
        }
    }
    
    def validate_commodity_trade(self, payload: Dict) -> Dict:
        """Validate commodity trade for risk"""
        commodity = payload["commodity_type"]
        position_size = payload["position_size"]["suggested_lots"]
        
        risk_params = self.COMMODITY_RISK_PARAMS.get(commodity, {})
        
        validation = {
            "is_valid": True,
            "warnings": [],
            "errors": []
        }
        
        # Check position size
        max_size = risk_params.get("max_position_size", 3)
        if position_size > max_size:
            validation["warnings"].append(
                f"Position size {position_size} exceeds max {max_size}"
            )
        
        # Check daily range
        daily_range = risk_params.get("daily_range_percent", 3.0)
        stop_loss = payload["risk_parameters"].get("stop_loss", 0)
        
        if isinstance(stop_loss, str):
            # Parse percentage
            if "%" in stop_loss:
                sl_percent = float(stop_loss.replace("%", ""))
                if sl_percent < daily_range * 0.5:
                    validation["warnings"].append(
                        f"Stop loss {sl_percent}% too tight for {commodity}"
                    )
        
        # Check margin requirements
        margin_per_lot = risk_params.get("margin_requirement", 50000)
        total_margin = position_size * margin_per_lot
        
        if total_margin > 100000:  # Arbitrary limit
            validation["warnings"].append(
                f"Total margin ₹{total_margin:,} may be too high"
            )
        
        # Check correlation risk
        correlation_risk = risk_params.get("correlation_risk", [])
        if correlation_risk:
            validation["warnings"].append(
                f"Watch correlation with: {', '.join(correlation_risk)}"
            )
        
        return validation