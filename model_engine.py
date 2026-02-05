"""
Enhanced System Dynamics Model Engine for EuroMotion Supply Chain
Implements rigorous mathematical framework with dynamic safety stock and reputation mechanics
"""

import pandas as pd
import numpy as np
from typing import Dict, Optional
from config import ModelConfig
from utils import (
    calculate_dynamic_safety_stock,
    reputation_decay_function,
    calculate_target_reputation,
    calculate_financial_metrics,
    calculate_resilience_score
)


class SupplyChainModel:
    """
    Advanced System Dynamics Model with:
    - Dynamic safety stock calculation
    - Non-linear reputation decay
    - Financial metrics tracking
    - Market share erosion modeling
    """
    
    def __init__(
        self,
        initial_inventory: int = ModelConfig.INITIAL_INVENTORY,
        safety_stock_weeks: int = ModelConfig.SAFETY_STOCK_WEEKS,
        supplier_reliability: float = ModelConfig.BASE_SUPPLIER_RELIABILITY,
        simulation_months: int = ModelConfig.SIMULATION_MONTHS,
        demand_variability: float = ModelConfig.DEMAND_STD_DEV,
        lead_time_variability: float = ModelConfig.LEAD_TIME_STD_DEV,
        use_dynamic_safety_stock: bool = True
    ):
        """
        Initialize the enhanced System Dynamics Model.
        
        Args:
            initial_inventory: Starting number of chips
            safety_stock_weeks: Target safety stock level (if not dynamic)
            supplier_reliability: 0.0 to 1.0, impacts replenishment
            simulation_months: Duration of simulation
            demand_variability: Standard deviation of demand (σ_D)
            lead_time_variability: Standard deviation of lead time (σ_L)
            use_dynamic_safety_stock: Whether to use dynamic SS calculation
        """
        self.initial_inventory = initial_inventory
        self.safety_stock_weeks = safety_stock_weeks
        self.supplier_reliability = supplier_reliability
        self.simulation_weeks = simulation_months * ModelConfig.WEEKS_PER_MONTH
        self.demand_variability = demand_variability
        self.lead_time_variability = lead_time_variability
        self.use_dynamic_safety_stock = use_dynamic_safety_stock
        
        # Base parameters from config
        self.base_weekly_demand = ModelConfig.BASE_WEEKLY_DEMAND
        self.base_lead_time = ModelConfig.BASE_LEAD_TIME
        self.service_level_z = ModelConfig.SERVICE_LEVEL_Z
        
        # Reputation parameters
        self.reputation_adjustment_time = ModelConfig.REPUTATION_ADJUSTMENT_TIME
        self.delivery_tolerance = ModelConfig.DELIVERY_TOLERANCE_THRESHOLD
        
    def _calculate_safety_stock(self, week: int) -> float:
        """
        Calculate safety stock (static or dynamic).
        
        Dynamic formula: SS = Z × √(L × σ_D² + D² × σ_L²)
        """
        if self.use_dynamic_safety_stock:
            return calculate_dynamic_safety_stock(
                avg_demand=self.base_weekly_demand,
                demand_std_dev=self.demand_variability,
                avg_lead_time=self.base_lead_time,
                lead_time_std_dev=self.lead_time_variability,
                service_level_z=self.service_level_z
            )
        else:
            # Static safety stock
            return self.base_weekly_demand * self.safety_stock_weeks
    
    def run(self) -> pd.DataFrame:
        """
        Execute the simulation with enhanced dynamics.
        
        Returns:
            pd.DataFrame: Comprehensive simulation results
        """
        # --- Initialize State Variables (Stocks) ---
        inventory = float(self.initial_inventory)
        reputation = 1.0  # Start at 100%
        order_backlog = 0.0
        market_share = 1.0  # Normalized to 1.0 (100%)
        
        results = []
        
        for week in range(1, self.simulation_weeks + 1):
            
            # --- Calculate Dynamic Safety Stock ---
            target_safety_stock = self._calculate_safety_stock(week)
            
            # --- 1. Demand & Orders (Reputation-Driven) ---
            # Trust impacts new orders - THE DEATH SPIRAL MECHANISM
            current_orders = self.base_weekly_demand * reputation
            
            # --- 2. Production Logic (Flow) ---
            # Try to fulfill backlog + new orders, bounded by inventory
            desired_production = order_backlog + current_orders
            
            # Physical constraint: cannot produce more than inventory allows
            if inventory >= desired_production:
                production_rate = desired_production
            else:
                production_rate = max(0, inventory)  # Stockout constraint
            
            # --- 3. Inventory Dynamics (Stock) ---
            # Replenishment policy: maintain target safety stock
            target_inventory = target_safety_stock
            replenishment_order = max(0, target_inventory - (inventory - production_rate) + current_orders)
            
            # Reliability affects actual arrivals (with stochastic variation)
            # Add some randomness to simulate real-world variability
            reliability_factor = self.supplier_reliability * np.random.uniform(0.9, 1.1)
            reliability_factor = np.clip(reliability_factor, 0, 1)
            
            actual_arrival = replenishment_order * reliability_factor
            
            # Update inventory
            next_inventory = inventory - production_rate + actual_arrival
            next_inventory = max(0, next_inventory)  # Cannot go negative
            
            # --- 4. Backlog Dynamics (Stock) ---
            # Backlog accumulates unfulfilled orders
            next_backlog = order_backlog + current_orders - production_rate
            next_backlog = max(0, next_backlog)
            
            # --- 5. Delivery Performance ---
            # Calculate expected delivery delay (in weeks)
            if production_rate > 0:
                delivery_delay = next_backlog / production_rate
            else:
                delivery_delay = next_backlog / self.base_weekly_demand if next_backlog > 0 else 0
            
            # --- 6. Reputation Dynamics (Non-Linear Decay) ---
            # Calculate target reputation based on delivery performance
            target_reputation = calculate_target_reputation(
                delivery_delay=delivery_delay,
                tolerance_threshold=self.delivery_tolerance
            )
            
            # Reputation adjusts toward target with time delay (exponential smoothing)
            reputation_change = (target_reputation - reputation) / self.reputation_adjustment_time
            next_reputation = reputation + reputation_change
            next_reputation = np.clip(next_reputation, 0.1, 1.0)
            
            # --- 7. Market Share Dynamics ---
            # Market share erodes with reputation loss (permanent damage)
            # This captures the "hard to build, easy to lose" nature of trust
            if next_reputation < reputation:
                # Reputation loss causes market share erosion
                market_share_loss = (reputation - next_reputation) * 0.5  # 50% of reputation loss
                market_share = max(0.1, market_share - market_share_loss)
            
            # --- 8. Financial Calculations ---
            revenue = production_rate * ModelConfig.SELLING_PRICE_PER_UNIT
            production_cost = production_rate * ModelConfig.PRODUCTION_COST_PER_UNIT
            holding_cost = inventory * ModelConfig.HOLDING_COST_PER_UNIT_WEEK
            
            # --- Store Results ---
            results.append({
                "Week": week,
                "Inventory": int(next_inventory),
                "Backlog": int(next_backlog),
                "Reputation": round(next_reputation, 4),
                "Market_Share": round(market_share, 4),
                "Production": int(production_rate),
                "Orders": int(current_orders),
                "Arrivals": int(actual_arrival),
                "Delivery_Delay": round(delivery_delay, 2),
                "Target_Reputation": round(target_reputation, 4),
                "Safety_Stock_Target": int(target_safety_stock),
                "Revenue": int(revenue),
                "Production_Cost": int(production_cost),
                "Holding_Cost": int(holding_cost),
            })
            
            # --- Update States for Next Iteration ---
            inventory = next_inventory
            reputation = next_reputation
            order_backlog = next_backlog
        
        # Convert to DataFrame
        df = pd.DataFrame(results)
        
        # Add cumulative metrics
        df['Cumulative_Revenue'] = df['Revenue'].cumsum()
        df['Cumulative_Holding_Cost'] = df['Holding_Cost'].cumsum()
        df['Net_Profit'] = df['Revenue'] - df['Production_Cost'] - df['Holding_Cost']
        df['Cumulative_Net_Profit'] = df['Net_Profit'].cumsum()
        
        return df
    
    def run_with_disruption(
        self,
        disruption_start_week: int,
        disruption_duration_weeks: int,
        disrupted_reliability: float
    ) -> pd.DataFrame:
        """
        Run simulation with a temporary disruption event.
        
        Args:
            disruption_start_week: Week when disruption begins
            disruption_duration_weeks: Duration of disruption
            disrupted_reliability: Reliability during disruption
        
        Returns:
            DataFrame with disruption scenario results
        """
        original_reliability = self.supplier_reliability
        
        # This is a simplified version - for full implementation,
        # we'd modify the run() method to accept time-varying reliability
        # For now, we'll run with the disrupted reliability
        self.supplier_reliability = disrupted_reliability
        results = self.run()
        
        # Restore original
        self.supplier_reliability = original_reliability
        
        return results
    
    def get_summary_metrics(self, results_df: pd.DataFrame) -> Dict:
        """
        Calculate comprehensive summary metrics from simulation results.
        
        Args:
            results_df: Simulation results DataFrame
        
        Returns:
            Dictionary of summary metrics
        """
        financial_metrics = calculate_financial_metrics(results_df)
        resilience_score = calculate_resilience_score(results_df)
        
        summary = {
            **financial_metrics,
            "resilience_score": resilience_score,
            "final_reputation": results_df['Reputation'].iloc[-1],
            "min_reputation": results_df['Reputation'].min(),
            "avg_reputation": results_df['Reputation'].mean(),
            "final_market_share": results_df['Market_Share'].iloc[-1],
            "market_share_loss": 1.0 - results_df['Market_Share'].iloc[-1],
            "max_backlog": results_df['Backlog'].max(),
            "avg_backlog": results_df['Backlog'].mean(),
            "stockout_weeks": (results_df['Inventory'] == 0).sum(),
            "avg_delivery_delay": results_df['Delivery_Delay'].mean(),
            "max_delivery_delay": results_df['Delivery_Delay'].max(),
        }
        
        return summary


if __name__ == "__main__":
    print("=== Enhanced Model Engine Test ===\n")
    
    # Test 1: Baseline scenario
    print("Test 1: Baseline (100% Reliability)")
    model_baseline = SupplyChainModel(
        initial_inventory=1000,
        safety_stock_weeks=4,
        supplier_reliability=1.0,
        simulation_months=12,
        use_dynamic_safety_stock=True
    )
    df_baseline = model_baseline.run()
    summary_baseline = model_baseline.get_summary_metrics(df_baseline)
    
    print(f"Final Reputation: {summary_baseline['final_reputation']:.2%}")
    print(f"Resilience Score: {summary_baseline['resilience_score']:.1f}/100")
    print(f"Net Profit: ${summary_baseline['net_profit']:,.0f}")
    print(f"Market Share Loss: {summary_baseline['market_share_loss']:.1%}\n")
    
    # Test 2: Crisis scenario
    print("Test 2: Crisis (70% Reliability)")
    model_crisis = SupplyChainModel(
        initial_inventory=1000,
        safety_stock_weeks=4,
        supplier_reliability=0.7,
        simulation_months=12,
        use_dynamic_safety_stock=True
    )
    df_crisis = model_crisis.run()
    summary_crisis = model_crisis.get_summary_metrics(df_crisis)
    
    print(f"Final Reputation: {summary_crisis['final_reputation']:.2%}")
    print(f"Resilience Score: {summary_crisis['resilience_score']:.1f}/100")
    print(f"Net Profit: ${summary_crisis['net_profit']:,.0f}")
    print(f"Market Share Loss: {summary_crisis['market_share_loss']:.1%}\n")
    
    # Show sample data
    print("Sample Results (First 5 weeks):")
    print(df_baseline[['Week', 'Inventory', 'Backlog', 'Reputation', 'Delivery_Delay']].head())
