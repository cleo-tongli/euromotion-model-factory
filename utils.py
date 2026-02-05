"""
Utility Functions for EuroMotion Model Factory
Mathematical helpers and calculation functions
"""

import numpy as np
import pandas as pd
from typing import Tuple, Dict


def calculate_dynamic_safety_stock(
    avg_demand: float,
    demand_std_dev: float,
    avg_lead_time: float,
    lead_time_std_dev: float,
    service_level_z: float = 1.65
) -> float:
    """
    Calculate dynamic safety stock using the formula:
    SS = Z × √(L × σ_D² + D² × σ_L²)
    
    Args:
        avg_demand: Average weekly demand (D)
        demand_std_dev: Standard deviation of demand (σ_D)
        avg_lead_time: Average lead time in weeks (L)
        lead_time_std_dev: Standard deviation of lead time (σ_L)
        service_level_z: Z-score for desired service level (default 1.65 for 95%)
    
    Returns:
        Dynamic safety stock in units
    """
    variance_component_1 = avg_lead_time * (demand_std_dev ** 2)
    variance_component_2 = (avg_demand ** 2) * (lead_time_std_dev ** 2)
    
    total_variance = variance_component_1 + variance_component_2
    safety_stock = service_level_z * np.sqrt(total_variance)
    
    return max(0, safety_stock)


def reputation_decay_function(
    delivery_delay: float,
    tolerance_threshold: float = 2.0,
    max_decay_rate: float = 0.08,
    min_decay_rate: float = 0.015
) -> float:
    """
    Non-linear reputation decay based on delivery delay.
    Uses a sigmoid-like function where reputation crashes rapidly
    once delays exceed tolerance threshold.
    
    Args:
        delivery_delay: Current delivery delay in weeks
        tolerance_threshold: OEM tolerance threshold in weeks
        max_decay_rate: Maximum decay rate for severe delays
        min_decay_rate: Minimum decay rate for minor delays
    
    Returns:
        Reputation change rate (negative for decay)
    """
    if delivery_delay <= 0.1:
        # No delay - reputation recovers slowly
        return 0.025
    
    # Calculate delay ratio
    delay_ratio = delivery_delay / tolerance_threshold
    
    if delay_ratio > 2.0:
        # Critical backlog (2+ times tolerance)
        return -max_decay_rate * delay_ratio
    elif delay_ratio > 1.0:
        # Significant backlog (exceeds tolerance)
        return -0.04 * delay_ratio
    elif delay_ratio > 0.5:
        # Minor backlog (approaching tolerance)
        return -min_decay_rate
    else:
        # Small delay - slow recovery
        return 0.025


def calculate_target_reputation(
    delivery_delay: float,
    tolerance_threshold: float = 2.0
) -> float:
    """
    Calculate target reputation based on delivery performance.
    Uses a sigmoid function for smooth non-linear decay.
    
    Args:
        delivery_delay: Current delivery delay in weeks
        tolerance_threshold: OEM tolerance threshold
    
    Returns:
        Target reputation (0-1)
    """
    if delivery_delay <= 0:
        return 1.0
    
    # Sigmoid function: 1 / (1 + exp(k * (x - threshold)))
    k = 2.0  # Steepness parameter
    x = delivery_delay / tolerance_threshold
    
    target = 1.0 / (1.0 + np.exp(k * (x - 1.0)))
    
    return np.clip(target, 0.1, 1.0)


def calculate_financial_metrics(
    results_df: pd.DataFrame,
    holding_cost_per_unit_week: float = 10,
    revenue_loss_per_backlog_unit: float = 50,
    production_cost_per_unit: float = 100,
    selling_price_per_unit: float = 150
) -> Dict[str, float]:
    """
    Calculate comprehensive financial metrics from simulation results.
    
    Args:
        results_df: Simulation results DataFrame
        holding_cost_per_unit_week: Cost to hold one unit for one week
        revenue_loss_per_backlog_unit: Potential revenue loss per backlog unit
        production_cost_per_unit: Cost to produce one unit
        selling_price_per_unit: Selling price per unit
    
    Returns:
        Dictionary of financial metrics
    """
    # Total holding cost
    total_holding_cost = results_df['Inventory'].sum() * holding_cost_per_unit_week
    
    # Revenue risk from backlog
    revenue_risk = results_df['Backlog'].sum() * revenue_loss_per_backlog_unit
    
    # Total production
    total_production = results_df['Production'].sum()
    
    # Revenue (actual sales)
    total_revenue = total_production * selling_price_per_unit
    
    # Production costs
    total_production_cost = total_production * production_cost_per_unit
    
    # Gross profit
    gross_profit = total_revenue - total_production_cost
    
    # Net profit (after holding costs)
    net_profit = gross_profit - total_holding_cost
    
    # EBITDA approximation
    ebitda = gross_profit - total_holding_cost
    
    # Working capital (average inventory value)
    avg_inventory = results_df['Inventory'].mean()
    working_capital = avg_inventory * production_cost_per_unit
    
    # ROCE (Return on Capital Employed)
    roce = (ebitda / working_capital) if working_capital > 0 else 0
    
    # Market share proxy (based on reputation)
    final_reputation = results_df['Reputation'].iloc[-1]
    initial_reputation = results_df['Reputation'].iloc[0]
    market_share_change = (final_reputation - initial_reputation) * 100
    
    return {
        "total_holding_cost": total_holding_cost,
        "revenue_risk": revenue_risk,
        "total_revenue": total_revenue,
        "gross_profit": gross_profit,
        "net_profit": net_profit,
        "ebitda": ebitda,
        "working_capital": working_capital,
        "roce": roce,
        "market_share_change_pct": market_share_change,
        "total_production": total_production,
    }


def calculate_resilience_score(
    results_df: pd.DataFrame,
    weights: Dict[str, float] = None
) -> float:
    """
    Calculate Supply Chain Resilience Score (0-100).
    
    Composite metric based on:
    - Average trust level
    - Inventory stability (low variance)
    - Backlog control (low average)
    - Production consistency
    
    Args:
        results_df: Simulation results DataFrame
        weights: Custom weights for each component
    
    Returns:
        Resilience score (0-100)
    """
    if weights is None:
        weights = {
            "trust": 0.40,
            "inventory_stability": 0.25,
            "backlog_control": 0.20,
            "production_consistency": 0.15,
        }
    
    # Trust component (0-100)
    avg_trust = results_df['Reputation'].mean() * 100
    trust_score = avg_trust
    
    # Inventory stability (lower variance is better)
    inventory_cv = results_df['Inventory'].std() / results_df['Inventory'].mean()
    inventory_score = max(0, 100 - (inventory_cv * 100))
    
    # Backlog control (lower is better)
    avg_backlog = results_df['Backlog'].mean()
    max_acceptable_backlog = 200
    backlog_score = max(0, 100 - (avg_backlog / max_acceptable_backlog * 100))
    
    # Production consistency
    production_cv = results_df['Production'].std() / results_df['Production'].mean()
    production_score = max(0, 100 - (production_cv * 100))
    
    # Weighted composite
    resilience_score = (
        weights["trust"] * trust_score +
        weights["inventory_stability"] * inventory_score +
        weights["backlog_control"] * backlog_score +
        weights["production_consistency"] * production_score
    )
    
    return np.clip(resilience_score, 0, 100)


def validate_scenario_config(config: Dict) -> Tuple[bool, str]:
    """
    Validate scenario configuration parameters.
    
    Args:
        config: Scenario configuration dictionary
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    required_keys = [
        "name", "initial_inventory", "safety_stock_weeks",
        "supplier_reliability", "simulation_months"
    ]
    
    for key in required_keys:
        if key not in config:
            return False, f"Missing required key: {key}"
    
    # Validate ranges
    if config["initial_inventory"] < 0:
        return False, "Initial inventory must be non-negative"
    
    if not (0 <= config["supplier_reliability"] <= 1.0):
        return False, "Supplier reliability must be between 0 and 1"
    
    if config["safety_stock_weeks"] < 0:
        return False, "Safety stock weeks must be non-negative"
    
    if config["simulation_months"] < 1:
        return False, "Simulation months must be at least 1"
    
    return True, "Valid configuration"


if __name__ == "__main__":
    # Test functions
    print("=== Testing Utility Functions ===\n")
    
    # Test dynamic safety stock
    ss = calculate_dynamic_safety_stock(
        avg_demand=200,
        demand_std_dev=30,
        avg_lead_time=4,
        lead_time_std_dev=1.5,
        service_level_z=1.65
    )
    print(f"Dynamic Safety Stock: {ss:.2f} units")
    
    # Test reputation decay
    for delay in [0, 1, 2, 4, 6]:
        decay = reputation_decay_function(delay, tolerance_threshold=2.0)
        target = calculate_target_reputation(delay, tolerance_threshold=2.0)
        print(f"Delay {delay}w: Decay={decay:+.4f}, Target Reputation={target:.2%}")
    
    # Test scenario validation
    test_config = {
        "name": "Test",
        "initial_inventory": 1000,
        "safety_stock_weeks": 4,
        "supplier_reliability": 0.9,
        "simulation_months": 24
    }
    is_valid, msg = validate_scenario_config(test_config)
    print(f"\nScenario Validation: {is_valid} - {msg}")
