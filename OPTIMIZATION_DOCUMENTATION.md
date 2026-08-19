# Optimization Documentation — Google OR-Tools Formulation

## Problem Formulation

The sample allocation optimization problem is formulated as a Mixed Integer Linear Program (MIP) solved via Google OR-Tools `SCIP`/`CBC` solvers.

### Decision Variables
- $x_{i, q} \in \{0, 1\}$: Binary decision variable indicating whether HCP $i$ is allocated sample quantity $q \in \{0, 10, 25, 50, 100, 150, 200\}$.

### Objective Function
- Primary Objective: **Maximize Total Expected Incremental Profit**:
  $$\max \sum_{i, q} \text{expected\_profit}_{i, q} \cdot x_{i, q}$$
  where:
  - $\text{incremental\_value}_{i, q} = \Delta \text{Rx}_{i, q} \times \text{revenue\_per\_rx}$
  - $\text{total\_cost}_{i, q} = q \times (\text{sample\_unit\_cost} + \text{distribution\_cost\_unit}) + \text{other\_cost}$
  - $\text{expected\_profit}_{i, q} = \text{incremental\_value}_{i, q} - \text{total\_cost}_{i, q}$

### Constraints
1. **Single Choice per HCP**: $\sum_q x_{i, q} \le 1, \quad \forall i \in \text{HCPs}$.
2. **Inventory Limit**: $\sum_{i, q} q \cdot x_{i, q} \le \text{Total Inventory}$.
3. **Budget Limit**: $\sum_{i, q} \text{total\_cost}_{i, q} \cdot x_{i, q} \le \text{Total Budget}$.
4. **HCP Eligibility**: $x_{i, q} = 0$ for all ineligible HCPs or mismatched specialties.

## AI vs Baseline Comparison
The optimizer automatically compares the AI solution against a Baseline Strategy (allocating fixed samples to top-scoring HCPs until inventory is exhausted) to quantify profit gain and ROI improvement.
