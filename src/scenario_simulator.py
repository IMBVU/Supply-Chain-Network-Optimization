import pandas as pd
from copy import deepcopy
from lp_model import build_network_lp, solve_and_extract


def run_scenario(
    base_plants,
    base_dcs,
    base_customers,
    base_costs,
    demand_multiplier=1.0,
    fuel_cost_multiplier=1.0,
    scenario_name="baseline",
):
    plants = deepcopy(base_plants)
    dcs = deepcopy(base_dcs)
    customers = deepcopy(base_customers)
    costs = deepcopy(base_costs)

    customers["demand"] = customers["demand"] * demand_multiplier
    costs["unit_cost"] = costs["unit_cost"] * fuel_cost_multiplier

    model, open_dc, flow_p_dc, flow_dc_c = build_network_lp(plants, dcs, customers, costs)
    status, total_cost, open_dc_sol, flow_p_dc_sol, flow_dc_c_sol = solve_and_extract(
        model, open_dc, flow_p_dc, flow_dc_c
    )

    summary = {
        "scenario": scenario_name,
        "status": status,
        "total_cost": total_cost,
        "demand_multiplier": demand_multiplier,
        "fuel_cost_multiplier": fuel_cost_multiplier,
        "open_dcs": sum(open_dc_sol.values()),
    }

    return summary


if __name__ == "__main__":
    plants = pd.read_csv("data/plants.csv")
    dcs = pd.read_csv("data/dcs.csv")
    customers = pd.read_csv("data/customers.csv")
    costs = pd.read_csv("data/transport_costs.csv")

    scenarios = []
    scenarios.append(run_scenario(plants, dcs, customers, costs, 1.0, 1.0, "baseline"))
    scenarios.append(run_scenario(plants, dcs, customers, costs, 1.2, 1.0, "demand_+20"))
    scenarios.append(run_scenario(plants, dcs, customers, costs, 1.0, 1.3, "fuel_+30"))

    pd.DataFrame(scenarios).to_csv("data/scenario_summary.csv", index=False)
    print("Wrote data/scenario_summary.csv")
