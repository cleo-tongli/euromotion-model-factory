"""
Enhanced CEO-Focused Dashboard for EuroMotion Model Factory
Implements strategic KPIs, scenario comparison, and natural language interface
"""

import streamlit as st
import pandas as pd
import altair as alt
import numpy as np
from typing import Dict, List

from model_engine import SupplyChainModel
from gen_ai_module import DataInterpreter
from config import ModelConfig, Scenarios, DashboardConfig
from utils import calculate_resilience_score

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================

st.set_page_config(
    page_title="EuroMotion Model Factory",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.8rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .kpi-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .scenario-badge {
        display: inline-block;
        padding: 0.3rem 0.8rem;
        border-radius: 15px;
        font-size: 0.9rem;
        font-weight: bold;
        margin: 0.2rem;
    }
    </style>
""", unsafe_allow_html=True)

# ============================================================================
# INITIALIZE
# ============================================================================

interpreter = DataInterpreter()

# Session state for scenario comparison
if 'scenarios_to_compare' not in st.session_state:
    st.session_state.scenarios_to_compare = []

# ============================================================================
# HEADER
# ============================================================================

st.markdown('<p class="main-header">🏭 EuroMotion Model Factory</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Strategic War Room - AI-Driven Supply Chain Simulation</p>', unsafe_allow_html=True)

# ============================================================================
# SIDEBAR - STRATEGIC CONTROLS
# ============================================================================

st.sidebar.header("⚙️ Strategic Controls")

# Mode selection
simulation_mode = st.sidebar.radio(
    "Simulation Mode",
    ["Custom Parameters", "Pre-configured Scenarios"],
    help="Choose between custom parameters or pre-configured scenarios"
)

if simulation_mode == "Pre-configured Scenarios":
    scenario_names = [s["name"] for s in Scenarios.get_all_scenarios()]
    selected_scenario_name = st.sidebar.selectbox(
        "Select Scenario",
        scenario_names,
        help="Choose a pre-configured scenario"
    )
    
    selected_scenario = Scenarios.get_scenario_by_name(selected_scenario_name)
    
    # Display scenario description
    st.sidebar.info(f"**Description:** {selected_scenario['description']}")
    
    # Extract parameters
    safety_stock_weeks = selected_scenario["safety_stock_weeks"]
    initial_inventory = selected_scenario["initial_inventory"]
    supplier_reliability_base = selected_scenario["supplier_reliability"]
    simulation_months = selected_scenario["simulation_months"]
    demand_variability = selected_scenario.get("demand_variability", 30)
    lead_time_variability = selected_scenario.get("lead_time_variability", 1.5)
    
else:
    # Custom parameters
    safety_stock_weeks = st.sidebar.slider(
        "🎯 Safety Stock Target (Weeks)",
        min_value=1,
        max_value=12,
        value=4,
        help="Target inventory level to buffer against disruptions"
    )
    
    initial_inventory = st.sidebar.slider(
        "📦 Initial Inventory (Units)",
        min_value=200,
        max_value=2000,
        value=1000,
        step=100,
        help="Starting chip inventory level"
    )
    
    supplier_reliability_base = st.sidebar.slider(
        "📊 Base Supplier Reliability",
        min_value=0.5,
        max_value=1.0,
        value=1.0,
        step=0.05,
        help="Baseline percentage of orders delivered on time"
    )
    
    simulation_months = st.sidebar.slider(
        "📅 Simulation Duration (Months)",
        min_value=6,
        max_value=36,
        value=24,
        step=6,
        help="How many months to simulate"
    )
    
    demand_variability = st.sidebar.slider(
        "📊 Demand Variability (σ_D)",
        min_value=10,
        max_value=100,
        value=30,
        help="Standard deviation of weekly demand"
    )
    
    lead_time_variability = st.sidebar.slider(
        "⏱️ Lead Time Variability (σ_L)",
        min_value=0.5,
        max_value=5.0,
        value=1.5,
        step=0.5,
        help="Standard deviation of supplier lead time"
    )

# Dynamic safety stock toggle
use_dynamic_ss = st.sidebar.checkbox(
    "Use Dynamic Safety Stock",
    value=True,
    help="Calculate safety stock dynamically based on variability"
)

st.sidebar.markdown("---")

# AI Intelligence Feed
st.sidebar.subheader("📰 Supplier Intelligence Feed")
email_input = st.sidebar.text_area(
    "Paste supplier email/news:",
    placeholder="e.g., 'Severe storm causing delays...'\n\nTry keywords:\nRisk: storm, strike, delay, shortage\nPositive: ahead, surplus, capacity increase",
    height=150
)

# ============================================================================
# AI ANALYSIS SECTION
# ============================================================================

reliability_adjustment = 0.0
ai_analysis = None

if email_input:
    st.markdown("## 🤖 AI Analyst Report")
    
    ai_analysis = interpreter.parse_supplier_email(email_input)
    
    col1, col2, col3, col4 = st.columns([1, 1, 1, 2])
    
    with col1:
        if ai_analysis['signal_type'] == 'negative':
            st.error("⚠️ RISK")
        elif ai_analysis['signal_type'] == 'positive':
            st.success("✅ POSITIVE")
        else:
            st.info("ℹ️ NEUTRAL")
    
    with col2:
        st.metric(
            "Severity",
            f"{ai_analysis['severity']:.1f}/10" if ai_analysis['severity'] > 0 else "N/A"
        )
    
    with col3:
        st.metric(
            "Confidence",
            f"{ai_analysis['confidence_score']:.0%}",
            help="AI confidence in this analysis"
        )
    
    with col4:
        st.metric(
            "Reliability Impact",
            f"{ai_analysis['reliability_adjustment']:+.2f}",
            delta=f"{ai_analysis['reliability_adjustment']*100:+.0f}%"
        )
    
    # Show hypothesis
    with st.expander("🔬 Falsifiable Hypothesis", expanded=False):
        st.info(ai_analysis['hypothesis'])
    
    # Show source quotes if available
    if ai_analysis['source_quotes']:
        with st.expander("📝 Source Quotes", expanded=False):
            for i, quote in enumerate(ai_analysis['source_quotes'], 1):
                st.markdown(f"**Quote {i}:** _{quote}_")
    
    reliability_adjustment = ai_analysis['reliability_adjustment']
    st.markdown("---")

# ============================================================================
# RUN SIMULATION
# ============================================================================

final_reliability = np.clip(supplier_reliability_base + reliability_adjustment, 0.1, 1.0)

# Show adjusted parameters
with st.expander("🔍 View Adjusted Simulation Parameters", expanded=False):
    param_col1, param_col2, param_col3, param_col4 = st.columns(4)
    param_col1.metric("Final Reliability", f"{final_reliability:.2%}")
    param_col2.metric("Safety Stock", f"{safety_stock_weeks} weeks")
    param_col3.metric("Initial Inventory", f"{initial_inventory} units")
    param_col4.metric("Dynamic SS", "Enabled" if use_dynamic_ss else "Disabled")

# Run model
model = SupplyChainModel(
    initial_inventory=initial_inventory,
    safety_stock_weeks=safety_stock_weeks,
    supplier_reliability=final_reliability,
    simulation_months=simulation_months,
    demand_variability=demand_variability,
    lead_time_variability=lead_time_variability,
    use_dynamic_safety_stock=use_dynamic_ss
)

results_df = model.run()
summary_metrics = model.get_summary_metrics(results_df)

# ============================================================================
# STRATEGIC KPI DASHBOARD
# ============================================================================

st.markdown(f"## 📊 Strategic KPIs ({simulation_months} Months)")

# Top-level strategic metrics
kpi_col1, kpi_col2, kpi_col3, kpi_col4, kpi_col5 = st.columns(5)

with kpi_col1:
    resilience_score = summary_metrics['resilience_score']
    st.metric(
        "🛡️ Resilience Score",
        f"{resilience_score:.1f}/100",
        help="Composite measure of supply chain health"
    )

with kpi_col2:
    final_reputation = summary_metrics['final_reputation']
    initial_reputation = results_df['Reputation'].iloc[0]
    reputation_change = (final_reputation - initial_reputation) * 100
    st.metric(
        "💚 OEM Trust",
        f"{final_reputation*100:.1f}%",
        delta=f"{reputation_change:+.1f}%"
    )

with kpi_col3:
    market_share_loss = summary_metrics['market_share_loss']
    st.metric(
        "📉 Market Share Loss",
        f"{market_share_loss*100:.1f}%",
        delta=f"{-market_share_loss*100:.1f}%",
        delta_color="inverse"
    )

with kpi_col4:
    roce = summary_metrics['roce']
    st.metric(
        "💰 ROCE",
        f"{roce:.1%}",
        help="Return on Capital Employed"
    )

with kpi_col5:
    net_profit = summary_metrics['net_profit']
    st.metric(
        "💵 Net Profit",
        f"${net_profit/1000:.0f}K"
    )

# Dynamic Alert System
st.markdown("### 🚨 System Health Status")

if final_reputation < DashboardConfig.TRUST_CRITICAL_THRESHOLD:
    st.error(f"""
    **CRITICAL ALERT**: Trust Index at {final_reputation:.0%} (below 70% threshold)!
    - Revenue at severe risk
    - Market share erosion: {market_share_loss*100:.1f}%
    - **Recommendation**: Immediately increase safety stock to {safety_stock_weeks + 4} weeks
    """)
elif final_reputation < DashboardConfig.TRUST_WARNING_THRESHOLD:
    st.warning(f"""
    **WARNING**: Trust Index declining to {final_reputation:.0%}
    - Monitor supplier reliability closely
    - Consider increasing safety stock buffer
    """)
elif summary_metrics['max_backlog'] > DashboardConfig.BACKLOG_WARNING_THRESHOLD:
    st.warning(f"""
    **WARNING**: High backlog detected ({summary_metrics['max_backlog']:.0f} units)
    - Production capacity may be insufficient
    - Review demand forecasts
    """)
else:
    st.success(f"""
    **HEALTHY**: Supply chain operating within normal parameters
    - Trust Index: {final_reputation:.0%}
    - Resilience Score: {resilience_score:.1f}/100
    - Continue current strategy
    """)

st.markdown("---")

# ============================================================================
# VISUALIZATION TABS
# ============================================================================

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📈 Operational Dynamics",
    "💚 Strategic Trust",
    "💰 Financial Performance",
    "📊 Scenario Comparison",
    "📉 Detailed Analysis"
])

with tab1:
    st.subheader("Inventory vs Order Backlog Over Time")
    
    # Prepare data for multi-line chart with legend
    chart_data = results_df[['Week', 'Inventory', 'Backlog']].melt(
        'Week', 
        var_name='Metric', 
        value_name='Units'
    )
    
    # Create chart with legend
    chart = alt.Chart(chart_data).mark_line(strokeWidth=3).encode(
        x=alt.X('Week:Q', title='Week'),
        y=alt.Y('Units:Q', title='Units'),
        color=alt.Color(
            'Metric:N',
            scale=alt.Scale(
                domain=['Inventory', 'Backlog'],
                range=[DashboardConfig.COLOR_INVENTORY, DashboardConfig.COLOR_BACKLOG]
            ),
            legend=alt.Legend(
                title="Metrics",
                orient='top-right',
                labelFontSize=12,
                titleFontSize=14
            )
        ),
        tooltip=[
            alt.Tooltip('Week:Q', title='Week'),
            alt.Tooltip('Metric:N', title='Metric'),
            alt.Tooltip('Units:Q', title='Units', format=',')
        ]
    ).properties(height=400)
    
    st.altair_chart(chart, use_container_width=True)
    
    # Show key metrics
    metric_col1, metric_col2, metric_col3 = st.columns(3)
    metric_col1.metric("Avg Inventory", f"{results_df['Inventory'].mean():.0f} units")
    metric_col2.metric("Max Backlog", f"{results_df['Backlog'].max():.0f} units")
    metric_col3.metric("Stockout Weeks", f"{summary_metrics['stockout_weeks']}")

with tab2:
    st.subheader("OEM Trust Index Evolution (The Key Strategic KPI)")
    
    # Trust chart with threshold
    trust_chart = alt.Chart(results_df).mark_area(
        line={'color': DashboardConfig.COLOR_TRUST, 'strokeWidth': 3},
        color=alt.Gradient(
            gradient='linear',
            stops=[
                alt.GradientStop(color='white', offset=0),
                alt.GradientStop(color='lightgreen', offset=0.5),
                alt.GradientStop(color=DashboardConfig.COLOR_TRUST, offset=1)
            ],
            x1=1, x2=1, y1=1, y2=0
        )
    ).encode(
        x=alt.X('Week:Q', title='Week'),
        y=alt.Y('Reputation:Q', scale=alt.Scale(domain=[0, 1.05]), title='Trust Index', axis=alt.Axis(format='%')),
        tooltip=[
            alt.Tooltip('Week:Q', title='Week'),
            alt.Tooltip('Reputation:Q', format='.2%', title='Trust'),
            alt.Tooltip('Delivery_Delay:Q', format='.1f', title='Delivery Delay (weeks)'),
            alt.Tooltip('Backlog:Q', title='Backlog')
        ]
    ).properties(height=400)
    
    # Add threshold lines with text annotations
    threshold_critical = alt.Chart(pd.DataFrame({'y': [0.7], 'label': ['🚨 Critical (70%)']})).mark_rule(
        color='red', strokeDash=[5, 5], strokeWidth=2
    ).encode(y='y:Q')
    
    critical_text = alt.Chart(pd.DataFrame({'y': [0.7], 'x': [0], 'label': ['🚨 Critical Threshold (70%)']})).mark_text(
        align='left', dx=5, dy=-5, color='red', fontWeight='bold', fontSize=11
    ).encode(
        x=alt.X('x:Q'),
        y=alt.Y('y:Q'),
        text='label:N'
    )
    
    threshold_warning = alt.Chart(pd.DataFrame({'y': [0.85]})).mark_rule(
        color='orange', strokeDash=[3, 3], strokeWidth=1
    ).encode(y='y:Q')
    
    warning_text = alt.Chart(pd.DataFrame({'y': [0.85], 'x': [0], 'label': ['⚠️ Warning (85%)']})).mark_text(
        align='left', dx=5, dy=-5, color='orange', fontWeight='bold', fontSize=11
    ).encode(
        x=alt.X('x:Q'),
        y=alt.Y('y:Q'),
        text='label:N'
    )
    
    st.altair_chart(trust_chart + threshold_critical + critical_text + threshold_warning + warning_text, use_container_width=True)
    
    # Trust statistics
    trust_col1, trust_col2, trust_col3, trust_col4 = st.columns(4)
    trust_col1.metric("Min Trust", f"{summary_metrics['min_reputation']*100:.1f}%")
    trust_col2.metric("Avg Trust", f"{summary_metrics['avg_reputation']*100:.1f}%")
    trust_col3.metric("Final Trust", f"{summary_metrics['final_reputation']*100:.1f}%")
    trust_col4.metric("Avg Delay", f"{summary_metrics['avg_delivery_delay']:.1f} weeks")

with tab3:
    st.subheader("Financial Performance & Trade-offs")
    
    # Financial metrics
    fin_col1, fin_col2, fin_col3 = st.columns(3)
    
    with fin_col1:
        st.metric(
            "💵 Total Revenue",
            f"${summary_metrics['total_revenue']/1000:.0f}K"
        )
        st.metric(
            "📦 Holding Cost",
            f"${summary_metrics['total_holding_cost']/1000:.0f}K"
        )
    
    with fin_col2:
        st.metric(
            "💰 Gross Profit",
            f"${summary_metrics['gross_profit']/1000:.0f}K"
        )
        st.metric(
            "⚠️ Revenue Risk",
            f"${summary_metrics['revenue_risk']/1000:.0f}K"
        )
    
    with fin_col3:
        st.metric(
            "📊 Net Profit",
            f"${summary_metrics['net_profit']/1000:.0f}K"
        )
        st.metric(
            "🏦 Working Capital",
            f"${summary_metrics['working_capital']/1000:.0f}K"
        )
    
    # Cumulative profit chart
    profit_chart = alt.Chart(results_df).mark_line(
        color='green', strokeWidth=3
    ).encode(
        x=alt.X('Week:Q', title='Week'),
        y=alt.Y('Cumulative_Net_Profit:Q', title='Cumulative Net Profit ($)'),
        tooltip=[
            alt.Tooltip('Week:Q', title='Week'),
            alt.Tooltip('Cumulative_Net_Profit:Q', title='Cumulative Net Profit ($)', format='$,.0f'),
            alt.Tooltip('Net_Profit:Q', title='Weekly Net Profit ($)', format='$,.0f')
        ]
    ).properties(height=300)
    
    st.altair_chart(profit_chart, use_container_width=True)
    
    # Strategic recommendation
    st.markdown("### 🎯 Strategic Trade-off Analysis")
    
    holding_cost = summary_metrics['total_holding_cost']
    revenue_risk = summary_metrics['revenue_risk']
    
    if revenue_risk > holding_cost * 1.5:
        st.error(f"""
        **INCREASE SAFETY STOCK**: Revenue risk (${revenue_risk:,.0f}) significantly exceeds holding costs (${holding_cost:,.0f}).
        - Recommendation: Increase safety stock to {safety_stock_weeks + 2}-{safety_stock_weeks + 4} weeks
        - Expected benefit: Reduced backlog and improved trust
        - Cost: Additional ${(safety_stock_weeks * 2) * 200 * 10:,.0f} in holding costs
        """)
    elif holding_cost > revenue_risk * 2:
        st.warning(f"""
        **OPTIMIZE INVENTORY**: Holding costs (${holding_cost:,.0f}) exceed revenue risk (${revenue_risk:,.0f}).
        - Recommendation: Consider reducing safety stock to {max(1, safety_stock_weeks - 2)} weeks if reliability remains high
        - Expected benefit: Lower inventory costs while maintaining service levels
        - Savings: Approximately ${(safety_stock_weeks * 2) * 200 * 10:,.0f}
        """)
    else:
        st.success(f"""
        **BALANCED STRATEGY**: Current safety stock level ({safety_stock_weeks} weeks) provides good balance.
        - Holding costs: ${holding_cost:,.0f}
        - Revenue risk: ${revenue_risk:,.0f}
        - Continue monitoring supplier reliability
        """)

with tab4:
    st.subheader("Scenario Comparison & War Gaming")
    
    st.info("Compare multiple scenarios to understand strategic trade-offs")
    
    # Scenario selector
    comparison_scenarios = st.multiselect(
        "Select scenarios to compare:",
        [s["name"] for s in Scenarios.get_all_scenarios()],
        default=[Scenarios.BASELINE["name"], Scenarios.CRISIS_4_WEEK["name"]]
    )
    
    if len(comparison_scenarios) > 0:
        comparison_results = []
        
        for scenario_name in comparison_scenarios:
            scenario = Scenarios.get_scenario_by_name(scenario_name)
            
            comp_model = SupplyChainModel(
                initial_inventory=scenario["initial_inventory"],
                safety_stock_weeks=scenario["safety_stock_weeks"],
                supplier_reliability=scenario["supplier_reliability"],
                simulation_months=scenario["simulation_months"],
                demand_variability=scenario.get("demand_variability", 30),
                lead_time_variability=scenario.get("lead_time_variability", 1.5),
                use_dynamic_safety_stock=True
            )
            
            comp_df = comp_model.run()
            comp_summary = comp_model.get_summary_metrics(comp_df)
            
            comparison_results.append({
                "Scenario": scenario_name,
                "Final Trust": f"{comp_summary['final_reputation']:.1%}",
                "Market Share Loss": f"{comp_summary['market_share_loss']:.1%}",
                "Net Profit": f"${comp_summary['net_profit']/1000:.0f}K",
                "Resilience Score": f"{comp_summary['resilience_score']:.1f}",
                "Max Backlog": f"{comp_summary['max_backlog']:.0f}",
            })
        
        # Display comparison table
        comparison_df = pd.DataFrame(comparison_results)
        st.dataframe(comparison_df, use_container_width=True)
    else:
        st.warning("Please select at least one scenario to compare")

with tab5:
    st.subheader("Complete Time Series Data")
    
    # Multi-line chart with enhanced legend
    chart_data = results_df[['Week', 'Inventory', 'Backlog', 'Production', 'Orders']].melt(
        'Week',
        var_name='Metric',
        value_name='Units'
    )
    
    detailed_chart = alt.Chart(chart_data).mark_line(strokeWidth=2.5).encode(
        x=alt.X('Week:Q', title='Week'),
        y=alt.Y('Units:Q', title='Units'),
        color=alt.Color(
            'Metric:N',
            scale=alt.Scale(
                domain=['Inventory', 'Backlog', 'Production', 'Orders'],
                range=[
                    DashboardConfig.COLOR_INVENTORY,
                    DashboardConfig.COLOR_BACKLOG,
                    DashboardConfig.COLOR_PRODUCTION,
                    DashboardConfig.COLOR_ORDERS
                ]
            ),
            legend=alt.Legend(
                title="Metric Type",
                orient='top-right',
                labelFontSize=11,
                titleFontSize=13
            )
        ),
        tooltip=[
            alt.Tooltip('Week:Q', title='Week'),
            alt.Tooltip('Metric:N', title='Metric'),
            alt.Tooltip('Units:Q', title='Units', format=',')
        ]
    ).properties(height=400)
    
    st.altair_chart(detailed_chart, use_container_width=True)
    
    # Show raw data
    with st.expander("📋 View Raw Simulation Data"):
        st.dataframe(results_df, use_container_width=True)
        
        # Download button
        csv = results_df.to_csv(index=False)
        st.download_button(
            label="📥 Download CSV",
            data=csv,
            file_name=f"euromotion_simulation_{simulation_months}m.csv",
            mime="text/csv"
        )

# ============================================================================
# FOOTER
# ============================================================================

st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; font-size: 0.9rem;'>
    <p><strong>EuroMotion Model Factory</strong> | System Dynamics Simulation Engine</p>
    <p>Powered by Advanced AI & Mathematical Modeling | © 2026</p>
</div>
""", unsafe_allow_html=True)
