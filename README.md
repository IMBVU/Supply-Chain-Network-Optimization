# Supply Chain Network Optimization & Scenario Simulator

This project builds a linear programming model to optimize a simple supply chain network:

- Generate synthetic plants, DCs, customers, and transportation costs
- Minimize total cost (transport + DC fixed cost) subject to capacity and demand constraints
- Decide which DCs to open and how much to ship along each route
- Run scenarios (demand spikes, fuel cost changes) and compare total cost and DC decisions

## Quickstart

```bash
pip install -r requirements.txt
python data/generate_sample_data.py
python src/lp_model.py
python src/scenario_simulator.py
```

Outputs are written into the `data/` folder.
# Supply-Chain-Network-Optimization
