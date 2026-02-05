# EuroMotion Model Factory

**AI-Driven Supply Chain Simulation for Strategic Decision-Making**

A production-grade System Dynamics simulation platform that combines mathematical rigor with Generative AI to analyze supply chain risks and optimize inventory strategy for automotive manufacturers.

---

## Table of Contents

- [Project Overview](#project-overview)
- [Core Principles](#core-principles)
- [System Architecture](#system-architecture)
- [Key Features](#key-features)
- [Installation](#installation)
- [Usage Guide](#usage-guide)
- [Dashboard Guide](#dashboard-guide)
- [Mathematical Framework](#mathematical-framework)
- [File Structure](#file-structure)
- [Example Scenarios](#example-scenarios)
- [Contributing](#contributing)
- [License](#license)

---

## Project Overview

### The Business Problem

EuroMotion, a European manufacturer of electronic control units (ECUs) for electric vehicles, faces a critical strategic dilemma: **How much safety stock should we maintain to protect customer trust without excessive inventory costs?**

The automotive semiconductor crisis of 2021-2023 exposed fundamental vulnerabilities:
- **Production Fragility**: Stockouts halt manufacturing regardless of other resources
- **Trust Erosion**: Delivery delays damage OEM relationships permanently
- **The Death Spiral**: Lower trust leads to fewer orders, less capital, and increased vulnerability

### The Solution

The Model Factory provides a **hybrid human-AI approach** to strategic decision-making by:
1. **Extracting insights** from unstructured supplier intelligence (emails, news)
2. **Simulating dynamics** using rigorous System Dynamics equations
3. **Visualizing trade-offs** through a CEO-friendly dashboard
4. **Recommending actions** based on quantitative scenario analysis

---

## Core Principles

### 1. System Dynamics Modeling

The simulation captures **feedback loops** and **time delays** that static analysis misses:

**The Death Spiral (Reinforcing Loop):**
```
Supply Disruption → Inventory Depletion → Production Stops
    → Backlog Grows → Delivery Delays → Trust Erodes
    → Future Orders Decline → Revenue Falls
    → Cannot Afford Safety Stock → MORE VULNERABLE
```

**The Safety Stock Buffer (Balancing Loop):**
```
Higher Safety Stock → Stable Production → On-Time Delivery
    → Trust Maintained → Consistent Orders → Healthy Revenue
    → Can Afford Safety Stock → RESILIENCE
```

### 2. Non-Linear Dynamics

Trust doesn't decay linearly - it has **tipping points**:
- Delays < 2 weeks: Minimal impact (-1.5%/week)
- Delays 2-4 weeks: Moderate decay (-4%/week)
- Delays > 4 weeks: **Rapid collapse (-8%/week)**

**Key Insight:** Trust erodes **3.2x faster** than it builds.

### 3. AI-Augmented Intelligence

The GenAI module transforms unstructured data into structured parameters:
- **Confidence Scoring**: Each prediction includes a 0-1 confidence score
- **Multi-Dimensional Risk**: Severity (1-10), Duration (weeks), Probability (0-1)
- **Falsifiable Hypotheses**: Testable predictions following academic standards
- **Evidence-Based**: Source quote extraction for transparency

---

## System Architecture

### Three-Layer Design

```
Layer 1: Knowledge Acquisition Engine (gen_ai_module.py)
    ↓ Extracts structured risk parameters from text
Layer 2: Simulation Core (model_engine.py, utils.py, config.py)
    ↓ Solves differential equations with weekly timesteps
Layer 3: Executive Interface (app.py)
    ↓ Visualizes strategic KPIs and scenarios
```

### Mathematical Rigor

**Dynamic Safety Stock Formula:**
```
SS = Z × √(L × σ_D² + D² × σ_L²)
```
Where:
- Z = Service level factor (1.65 for 95%)
- L = Average lead time (weeks)
- σ_D = Standard deviation of demand
- σ_L = Standard deviation of lead time
- D = Average demand

**Reputation Decay (Sigmoid Function):**
```
Target_Reputation = 1 / (1 + exp(k × (Delay_Ratio - 1)))
Reputation(t+1) = Reputation(t) + (Target - Reputation) / Adjustment_Time
```

**Market Share Erosion:**
```
if Reputation decreases:
    Market_Share -= (Reputation_Loss × 0.5)  # Permanent damage
```

---

## Key Features

### Strategic KPIs
- **Resilience Score** (0-100): Composite supply chain health metric
- **OEM Trust Index**: Current reputation level with critical thresholds
- **Market Share Loss**: Permanent damage tracking
- **ROCE**: Return on Capital Employed
- **Net Profit**: Bottom-line financial impact

### Scenario War Gaming
Pre-configured scenarios for strategic planning:
- **Baseline**: Current policy (100% reliability)
- **Crisis**: 4-week disruption (70% reliability)
- **High Safety Stock**: 8-week buffer strategy
- **Dual Sourcing**: Diversified supplier approach
- **Extreme Volatility**: Semiconductor crisis simulation

### Dynamic Alert System
- **CRITICAL**: Trust < 70% - Immediate action required
- **WARNING**: Trust < 85% - Monitor closely
- **HEALTHY**: Normal operations

### Enhanced Visualizations
- Inventory vs Backlog dynamics
- Trust Index evolution with threshold lines
- Cumulative financial performance
- Multi-metric time series analysis
- Side-by-side scenario comparison

---

## Installation

### Prerequisites
- Python 3.9 or higher
- pip package manager

### Setup

1. Clone the repository:
```bash
git clone https://github.com/yourusername/euromotion-model-factory.git
cd euromotion-model-factory
```

2. Install dependencies:
```bash
pip install streamlit pandas numpy altair
```

3. Verify installation:
```bash
python model_engine.py
python gen_ai_module.py
```

---

## Usage Guide

### Running the Dashboard

```bash
streamlit run app.py
```

The dashboard will open in your browser at `http://localhost:8501`

### Basic Workflow

1. **Choose Simulation Mode** (Sidebar)
   - **Pre-configured Scenarios**: Select from 5 strategic alternatives
   - **Custom Parameters**: Adjust sliders for safety stock, reliability, variability

2. **Input Supplier Intelligence** (Optional)
   - Paste supplier emails or news in the text area
   - AI automatically extracts risk parameters
   - View confidence scores and hypotheses

3. **Run Simulation**
   - System automatically runs with adjusted parameters
   - Results appear in real-time across 5 tabs

4. **Analyze Results**
   - Review Strategic KPIs at the top
   - Check Dynamic Alert System for recommendations
   - Explore detailed visualizations in tabs

5. **Compare Scenarios** (Tab 4)
   - Select multiple scenarios to compare
   - View side-by-side metrics table
   - Identify optimal strategy

---

## Dashboard Guide

### Understanding the Interface

#### Top Section: Strategic KPIs
Five critical metrics displayed prominently:

1. **Resilience Score (0-100)**
   - 90-100: Excellent - Highly resilient supply chain
   - 70-89: Good - Adequate buffers in place
   - 50-69: Fair - Vulnerable to disruptions
   - <50: Poor - Critical intervention needed

2. **OEM Trust Index**
   - >85%: Healthy relationship with OEMs
   - 70-85%: Warning zone - monitor closely
   - <70%: Critical - revenue at risk

3. **Market Share Loss**
   - Tracks permanent damage from reputation erosion
   - Even if trust recovers, lost customers don't automatically return

4. **ROCE (Return on Capital Employed)**
   - >20%: Excellent capital efficiency
   - 10-20%: Good performance
   - <10%: Review inventory strategy

5. **Net Profit**
   - Bottom-line financial impact
   - Accounts for revenue, production costs, and holding costs

#### Alert System
Color-coded recommendations based on simulation results:
- **Red (CRITICAL)**: Trust below 70% - immediate action required
- **Yellow (WARNING)**: Trust below 85% or high backlog - monitor closely
- **Green (HEALTHY)**: Normal operations - continue current strategy

#### Tab 1: Operational Dynamics
**Chart:** Inventory vs Order Backlog Over Time

**How to Read:**
- **Blue line (Inventory)**: Available chip stock
- **Orange line (Backlog)**: Unfulfilled orders accumulating
- **Ideal Pattern**: Inventory stable, Backlog near zero
- **Warning Signs**: Inventory declining, Backlog rising

**Key Metrics Below Chart:**
- **Avg Inventory**: Typical stock level maintained
- **Max Backlog**: Worst-case order accumulation
- **Stockout Weeks**: Number of weeks with zero inventory

#### Tab 2: Strategic Trust
**Chart:** OEM Trust Index Evolution

**How to Read:**
- **Green area**: Trust level over time (0-100%)
- **Red dashed line (70%)**: Critical threshold - below this, OEMs start qualifying alternatives
- **Orange dashed line (85%)**: Warning threshold - trust declining
- **Ideal Pattern**: Trust stays above 85% throughout simulation
- **Warning Signs**: Trust approaching or crossing thresholds

**Trust Statistics:**
- **Min Trust**: Lowest point during simulation
- **Avg Trust**: Average trust level maintained
- **Final Trust**: Ending reputation state
- **Avg Delay**: Average delivery delay in weeks

#### Tab 3: Financial Performance
**Metrics Grid:**
- **Total Revenue**: Sales from production
- **Holding Cost**: Cost of maintaining inventory
- **Gross Profit**: Revenue minus production costs
- **Revenue Risk**: Potential loss from backlog
- **Net Profit**: Bottom line after all costs
- **Working Capital**: Inventory value tied up

**Chart:** Cumulative Net Profit
- **Green line**: Running total of weekly profits
- **Upward slope**: Profitable operations
- **Flat/declining**: Financial stress

**Strategic Recommendation Box:**
Automated analysis comparing holding costs vs revenue risk:
- **INCREASE SAFETY STOCK**: Revenue risk >> Holding costs
- **OPTIMIZE INVENTORY**: Holding costs >> Revenue risk
- **BALANCED STRATEGY**: Current level is optimal

#### Tab 4: Scenario Comparison
**Purpose:** Compare multiple strategic alternatives side-by-side

**How to Use:**
1. Select 2-5 scenarios from dropdown
2. View comparison table with key metrics
3. Identify which strategy performs best

**Metrics Compared:**
- Final Trust
- Market Share Loss
- Net Profit
- Resilience Score
- Max Backlog

**Decision Framework:**
- **Best for resilience**: Highest Resilience Score, lowest Market Share Loss
- **Best for profit**: Highest Net Profit (but check trust levels)
- **Balanced**: Good trust (>85%) with acceptable profit

#### Tab 5: Detailed Analysis
**Chart:** Complete Time Series Data

**Four Lines:**
- **Blue (Inventory)**: Stock levels
- **Orange (Backlog)**: Unfulfilled orders
- **Red (Production)**: Weekly output
- **Purple (Orders)**: New orders received

**How to Read:**
- **Healthy Pattern**: Production matches Orders, Inventory stable, Backlog low
- **Crisis Pattern**: Orders decline (trust erosion), Production drops (stockout), Backlog rises

**Raw Data Table:**
- Click "View Raw Simulation Data" to see all variables
- Download CSV for external analysis

---

## Mathematical Framework

### State Variables (Stocks)
- **Inventory(t)**: Available chip stock (units)
- **Reputation(t)**: OEM trust index (0-1)
- **Backlog(t)**: Unfulfilled orders (units)
- **Market_Share(t)**: Normalized market position (0-1)

### Flow Equations

**Inventory Dynamics:**
```
Inventory(t+1) = Inventory(t) - Production(t) + Arrivals(t) × Reliability
```

**Production Constraint:**
```
Production(t) = min(Desired_Production, Available_Inventory)
```

**Backlog Accumulation:**
```
Backlog(t+1) = Backlog(t) + New_Orders(t) - Production(t)
```

**Reputation Update:**
```
Delivery_Delay = Backlog / Production
Target_Reputation = 1 / (1 + exp(2 × (Delay_Ratio - 1)))
Reputation(t+1) = Reputation(t) + (Target - Reputation) / 8
```

**Orders (Death Spiral Mechanism):**
```
New_Orders(t) = Base_Demand × Reputation(t)
```

### Financial Calculations

**Weekly Metrics:**
```
Revenue = Production × Selling_Price
Production_Cost = Production × Unit_Cost
Holding_Cost = Inventory × Holding_Cost_Per_Unit_Week
Net_Profit = Revenue - Production_Cost - Holding_Cost
```

**Cumulative Metrics:**
```
ROCE = EBITDA / Working_Capital
Working_Capital = Avg_Inventory × Unit_Cost
```

---

## File Structure

```
Industrial AI/
├── README.md                 # This file
├── config.py                 # Centralized configuration (180 lines)
├── utils.py                  # Mathematical utilities (280 lines)
├── model_engine.py           # Simulation engine (320 lines)
├── gen_ai_module.py          # AI interpreter (380 lines)
├── app.py                    # Dashboard interface (630 lines)
└── presentation/
    ├── report.md             # Academic technical report
    ├── slides.md             # Presentation slides
    └── README.md             # Presentation documentation
```

**Total:** ~1,790 lines of production-grade code

---

## Example Scenarios

### Scenario 1: Baseline Performance

**Setup:**
- Safety Stock: 4 weeks
- Supplier Reliability: 100%
- Duration: 24 months

**Expected Results:**
- Final Trust: 100%
- Resilience Score: 99.4/100
- Net Profit: $144K
- Market Share Loss: 0%

**Interpretation:** With perfect reliability, 4 weeks of safety stock is sufficient.

---

### Scenario 2: Supply Chain Crisis

**Setup:**
- Safety Stock: 4 weeks (same)
- Supplier Reliability: 70% (disrupted)
- Duration: 24 months

**Expected Results:**
- Final Trust: ~42% (collapsed)
- Max Backlog: 1,847 units
- Market Share Loss: ~30%
- Revenue Risk: $92K

**Interpretation:** Low reliability causes trust collapse and permanent market damage. System recommends increasing safety stock to 8-10 weeks.

---

### Scenario 3: Strategic Buffer

**Setup:**
- Safety Stock: 8 weeks (doubled)
- Supplier Reliability: 70% (same disruption)
- Duration: 24 months

**Expected Results:**
- Final Trust: 89% (protected)
- Max Backlog: 124 units (controlled)
- Market Share Loss: <5%
- Additional Holding Cost: +$477K
- Revenue Risk Avoided: $86K+

**ROI Analysis:**
- **Direct Savings**: $86K in revenue loss avoided
- **Intangible Value**: Market reputation preserved
- **Strategic Verdict**: Insurance premium prevents catastrophic collapse

---

## How to Present to Others

### Live Demo Script

**Step 1: Introduction (2 minutes)**
```
"This is the EuroMotion Model Factory - an AI-driven simulation platform 
for supply chain risk management. It helps answer the question: 
How much safety stock do we need to protect customer trust?"
```

**Step 2: Show Baseline Scenario (3 minutes)**
1. Select "Pre-configured Scenarios" → "Baseline: Current Policy"
2. Point to Strategic KPIs: "With 100% reliability, we maintain perfect trust"
3. Open Tab 1: "Inventory stays stable, no backlog accumulation"
4. Open Tab 2: "Trust remains at 100% throughout 24 months"

**Step 3: Demonstrate Crisis (5 minutes)**
1. Select "Crisis: 4-Week Disruption"
2. Point to Alert System: "Notice the CRITICAL alert - trust below 70%"
3. Show Tab 1: "Inventory depletes, backlog grows rapidly"
4. Show Tab 2: "Trust collapses below critical threshold"
5. Highlight Market Share Loss: "We lose 30% market share permanently"

**Step 4: Show Solution (4 minutes)**
1. Select "High Safety Stock: 8-Week Buffer"
2. Compare KPIs: "Trust protected at 89%, market share loss <5%"
3. Open Tab 3: "Yes, holding costs increase by $477K..."
4. Point to recommendation: "...but we avoid $86K+ revenue loss and protect reputation"

**Step 5: AI Intelligence Demo (3 minutes)**
1. Paste example text: "Severe storm causing major delays in chip deliveries"
2. Show AI analysis: "Severity 10/10, Confidence 90%, Reliability drops to 50%"
3. Point to hypothesis: "AI generates testable prediction"
4. Show updated simulation: "Parameters automatically adjusted"

**Step 6: Scenario Comparison (3 minutes)**
1. Go to Tab 4: Scenario Comparison
2. Select: Baseline, Crisis, High Safety Stock
3. Show comparison table: "Side-by-side metrics reveal optimal strategy"
4. Conclusion: "8-week safety stock provides best balance"

**Total Time:** 20 minutes

### Key Talking Points

**For Technical Audience:**
- "Uses System Dynamics differential equations, not static analysis"
- "Dynamic safety stock formula: SS = Z × √(L×σ_D² + D²×σ_L²)"
- "Non-linear reputation decay with sigmoid function"
- "AI confidence scoring and falsifiable hypotheses"

**For Business Audience:**
- "Reveals the 'death spiral' where supply disruptions erode trust"
- "Trust erodes 3.2x faster than it builds - prevention is key"
- "Safety stock is insurance, not a cost center"
- "Quantifies the trade-off: $477K insurance vs $50M+ market value at risk"

**For Executive Audience:**
- "Strategic KPIs at a glance: Resilience, Trust, Market Share, ROCE, Profit"
- "Dynamic alerts tell you when to act"
- "Scenario war gaming tests strategies before committing capital"
- "Transforms supply chain uncertainty into strategic clarity"

---

## Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/enhancement`)
3. Commit your changes (`git commit -am 'Add new feature'`)
4. Push to the branch (`git push origin feature/enhancement`)
5. Create a Pull Request

### Development Priorities
- Real LLM integration (GPT-4/Claude API)
- Multi-echelon supply network modeling
- Stochastic demand patterns
- ML-based optimization engine
- ERP integration (SAP/Oracle)

---

## License

MIT License - see LICENSE file for details

---

## Contact

For questions or collaboration opportunities:
- Project Repository: https://github.com/yourusername/euromotion-model-factory
- Issues: https://github.com/yourusername/euromotion-model-factory/issues

---

## Acknowledgments

This project implements concepts from:
- System Dynamics methodology (Jay Forrester, MIT)
- Supply Chain Risk Management literature
- AI-augmented decision-making frameworks
- Automotive industry best practices

**Built with:** Python, Streamlit, Pandas, NumPy, Altair
