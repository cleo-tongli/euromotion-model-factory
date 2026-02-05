"""
Configuration Management for EuroMotion Model Factory
Centralized parameter definitions and scenario configurations
"""

import numpy as np

# ============================================================================
# MODEL PARAMETERS
# ============================================================================

class ModelConfig:
    """Core simulation parameters"""
    
    # Time settings
    SIMULATION_MONTHS = 24
    WEEKS_PER_MONTH = 4
    DT = 1  # Weekly timestep
    
    # Demand parameters
    BASE_WEEKLY_DEMAND = 200  # units/week
    DEMAND_MEAN = 200
    DEMAND_STD_DEV = 30  # σ_D: Standard deviation of demand
    
    # Supplier parameters
    BASE_SUPPLIER_RELIABILITY = 1.0  # 100% reliable baseline
    BASE_LEAD_TIME = 4  # weeks
    LEAD_TIME_STD_DEV = 1.5  # σ_L: Standard deviation of lead time
    
    # Inventory parameters
    INITIAL_INVENTORY = 1000  # units
    SAFETY_STOCK_WEEKS = 4  # Default safety stock coverage
    SERVICE_LEVEL_Z = 1.65  # Z-score for 95% service level
    
    # Reputation parameters
    INITIAL_REPUTATION = 1.0  # 100% reputation
    REPUTATION_ADJUSTMENT_TIME = 8  # weeks to adjust reputation
    DELIVERY_TOLERANCE_THRESHOLD = 2  # weeks - OEM tolerance for delays
    REPUTATION_DECAY_RATE = 0.08  # Severe decay rate
    REPUTATION_RECOVERY_RATE = 0.025  # Slow recovery rate
    
    # Financial parameters
    HOLDING_COST_PER_UNIT_WEEK = 10  # $ per unit per week
    REVENUE_LOSS_PER_BACKLOG_UNIT = 50  # $ potential loss per backlog unit
    PRODUCTION_COST_PER_UNIT = 100  # $ per unit
    SELLING_PRICE_PER_UNIT = 150  # $ per unit
    
    # Production parameters
    PRODUCTION_COMPONENT_RATIO = 1  # 1 chip per ECU


# ============================================================================
# SCENARIO DEFINITIONS
# ============================================================================

class Scenarios:
    """Pre-configured simulation scenarios"""
    
    BASELINE = {
        "name": "Baseline: Current Policy",
        "description": "Normal operations with 100% supplier reliability",
        "initial_inventory": 1000,
        "safety_stock_weeks": 4,
        "supplier_reliability": 1.0,
        "simulation_months": 24,
        "demand_variability": 30,
        "lead_time_variability": 1.5,
    }
    
    CRISIS_4_WEEK = {
        "name": "Crisis: 4-Week Disruption",
        "description": "Supplier reliability drops to 70% for 4 weeks",
        "initial_inventory": 1000,
        "safety_stock_weeks": 4,
        "supplier_reliability": 0.7,
        "simulation_months": 24,
        "demand_variability": 30,
        "lead_time_variability": 3.0,  # Higher variability during crisis
        "disruption_start_week": 12,
        "disruption_duration_weeks": 4,
    }
    
    HIGH_SAFETY_STOCK = {
        "name": "Strategic Buffer: 8-Week Safety Stock",
        "description": "Increased safety stock to protect against disruptions",
        "initial_inventory": 1000,
        "safety_stock_weeks": 8,
        "supplier_reliability": 0.7,
        "simulation_months": 24,
        "demand_variability": 30,
        "lead_time_variability": 3.0,
    }
    
    DUAL_SOURCING = {
        "name": "Dual Sourcing: 70% Primary + 30% Backup",
        "description": "Diversified supplier strategy",
        "initial_inventory": 1000,
        "safety_stock_weeks": 4,
        "supplier_reliability": 0.85,  # Blended reliability
        "simulation_months": 24,
        "demand_variability": 25,  # Lower variability with dual sourcing
        "lead_time_variability": 1.8,
    }
    
    EXTREME_VOLATILITY = {
        "name": "Extreme Volatility: Semiconductor Crisis",
        "description": "Prolonged supply chain chaos",
        "initial_inventory": 1000,
        "safety_stock_weeks": 4,
        "supplier_reliability": 0.5,
        "simulation_months": 24,
        "demand_variability": 50,
        "lead_time_variability": 5.0,
    }
    
    @classmethod
    def get_all_scenarios(cls):
        """Return list of all scenario configurations"""
        return [
            cls.BASELINE,
            cls.CRISIS_4_WEEK,
            cls.HIGH_SAFETY_STOCK,
            cls.DUAL_SOURCING,
            cls.EXTREME_VOLATILITY,
        ]
    
    @classmethod
    def get_scenario_by_name(cls, name):
        """Retrieve scenario configuration by name"""
        for scenario in cls.get_all_scenarios():
            if scenario["name"] == name:
                return scenario
        return None


# ============================================================================
# AI CONFIGURATION
# ============================================================================

class AIConfig:
    """GenAI module configuration"""
    
    # Confidence thresholds
    MIN_CONFIDENCE_THRESHOLD = 0.6  # Minimum confidence to accept AI output
    HIGH_CONFIDENCE_THRESHOLD = 0.8  # High confidence threshold
    
    # Risk severity scale
    SEVERITY_LOW = 3
    SEVERITY_MEDIUM = 6
    SEVERITY_HIGH = 9
    
    # Keyword weights for risk detection
    RISK_KEYWORDS = {
        "critical": {"weight": 1.0, "severity": 9},
        "severe": {"weight": 0.9, "severity": 8},
        "major": {"weight": 0.8, "severity": 7},
        "storm": {"weight": 0.7, "severity": 7},
        "strike": {"weight": 0.8, "severity": 8},
        "fire": {"weight": 0.9, "severity": 9},
        "shortage": {"weight": 0.7, "severity": 7},
        "delay": {"weight": 0.6, "severity": 6},
        "disruption": {"weight": 0.7, "severity": 7},
        "halt": {"weight": 0.8, "severity": 8},
        "quality issue": {"weight": 0.6, "severity": 6},
    }
    
    POSITIVE_KEYWORDS = {
        "ahead": {"weight": 0.5, "impact": 0.1},
        "surplus": {"weight": 0.6, "impact": 0.15},
        "capacity increase": {"weight": 0.7, "impact": 0.2},
        "resolved": {"weight": 0.6, "impact": 0.15},
        "early": {"weight": 0.5, "impact": 0.1},
        "improved": {"weight": 0.5, "impact": 0.1},
    }


# ============================================================================
# DASHBOARD CONFIGURATION
# ============================================================================

class DashboardConfig:
    """Dashboard UI configuration"""
    
    # KPI thresholds
    TRUST_CRITICAL_THRESHOLD = 0.70  # Below 70% is critical
    TRUST_WARNING_THRESHOLD = 0.85  # Below 85% is warning
    BACKLOG_WARNING_THRESHOLD = 500  # units
    
    # Chart colors
    COLOR_INVENTORY = "#1f77b4"  # Blue
    COLOR_BACKLOG = "#ff7f0e"  # Orange
    COLOR_TRUST = "#2ca02c"  # Green
    COLOR_PRODUCTION = "#d62728"  # Red
    COLOR_ORDERS = "#9467bd"  # Purple
    
    # Scenario comparison colors
    SCENARIO_COLORS = [
        "#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd"
    ]
    
    # Natural Language Interface
    NLI_ENABLED = True
    NLI_SAMPLE_QUERIES = [
        "What happens to market share if we increase safety stock by 20%?",
        "How does a 4-week supplier delay impact our reputation?",
        "Compare baseline vs high safety stock scenarios",
        "What is the optimal safety stock level?",
    ]


if __name__ == "__main__":
    # Validation and testing
    print("=== Model Configuration ===")
    print(f"Base Demand: {ModelConfig.BASE_WEEKLY_DEMAND} units/week")
    print(f"Safety Stock: {ModelConfig.SAFETY_STOCK_WEEKS} weeks")
    print(f"Service Level Z: {ModelConfig.SERVICE_LEVEL_Z}")
    
    print("\n=== Available Scenarios ===")
    for scenario in Scenarios.get_all_scenarios():
        print(f"- {scenario['name']}: {scenario['description']}")
    
    print("\n=== AI Configuration ===")
    print(f"Min Confidence: {AIConfig.MIN_CONFIDENCE_THRESHOLD}")
    print(f"Risk Keywords: {len(AIConfig.RISK_KEYWORDS)}")
    print(f"Positive Keywords: {len(AIConfig.POSITIVE_KEYWORDS)}")
