import pulp
import pandas as pd


def build_network_lp(plants, dcs, customers, costs):
    model = pulp.LpProblem("Network_Optimization", pulp.LpMinimize)

    open_dc = pulp.LpVariable.dicts("OpenDC", dcs["dc_id"], lowBound=0, upBound=1, cat="Binary")

    flow_p_dc = {}
    for _, row in costs[(costs["source_type"] == "plant") & (costs["dest_type"] == "dc")].iterrows():
        key = (row["source_id"], row["dest_id"])
        flow_p_dc[key] = pulp.LpVariable(f"Flow_Plant_{key[0]}_DC_{key[1]}", lowBound=0)

    flow_dc_c = {}
    for _, row in costs[(costs["source_type"] == "dc") & (costs["dest_type"] == "customer")].iterrows():
        key = (row["source_id"], row["dest_id"])
        flow_dc_c[key] = pulp.LpVariable(f"Flow_DC_{key[0]}_Cust_{key[1]}", lowBound=0)

    transport_cost_terms = []
    for _, row in costs.iterrows():
        s_type = row["source_type"]
        s_id = row["source_id"]
        d_type = row["dest_type"]
        d_id = row["dest_id"]
        c = row["unit_cost"]

        if s_type == "plant" and d_type == "dc":
            var = flow_p_dc[(s_id, d_id)]
        elif s_type == "dc" and d_type == "customer":
            var = flow_dc_c[(s_id, d_id)]
        else:
            continue

        transport_cost_terms.append(c * var)

    fixed_cost_terms = [
        open_dc[dc] * dcs.set_index("dc_id").loc[dc, "fixed_cost"] for dc in dcs["dc_id"]
    ]

    model += pulp.lpSum(transport_cost_terms) + pulp.lpSum(fixed_cost_terms), "Total_Cost"

    for _, p in plants.iterrows():
        plant_id = p["plant_id"]
        cap = p["capacity"]
        outflow = pulp.lpSum(
            var for (p_id, dc_id), var in flow_p_dc.items() if p_id == plant_id
        )
        model += outflow <= cap, f"PlantCapacity_{plant_id}"

    for _, d in dcs.iterrows():
        dc_id = d["dc_id"]

        inflow = pulp.lpSum(
            var for (p_id, dc), var in flow_p_dc.items() if dc == dc_id
        )
        outflow = pulp.lpSum(
            var for (dc, c_id), var in flow_dc_c.items() if dc == dc_id
        )

        model += inflow >= outflow, f"DC_FlowBalance_{dc_id}"
        model += outflow <= open_dc[dc_id] * 10**9, f"DC_OpenConstraint_{dc_id}"

    for _, c in customers.iterrows():
        cust_id = c["cust_id"]
        demand = c["demand"]
        inflow = pulp.lpSum(
            var for (dc_id, cid), var in flow_dc_c.items() if cid == cust_id
        )
        model += inflow >= demand, f"CustomerDemand_{cust_id}"

    return model, open_dc, flow_p_dc, flow_dc_c


def solve_and_extract(model, open_dc, flow_p_dc, flow_dc_c):
    model.solve(pulp.PULP_CBC_CMD(msg=False))

    status = pulp.LpStatus[model.status]
    total_cost = pulp.value(model.objective)

    open_dc_solution = {k: v.value() for k, v in open_dc.items()}
    flow_p_dc_solution = {k: v.value() for k, v in flow_p_dc.items()}
    flow_dc_c_solution = {k: v.value() for k, v in flow_dc_c.items()}

    return status, total_cost, open_dc_solution, flow_p_dc_solution, flow_dc_c_solution


if __name__ == "__main__":
    plants = pd.read_csv("data/plants.csv")
    dcs = pd.read_csv("data/dcs.csv")
    customers = pd.read_csv("data/customers.csv")
    costs = pd.read_csv("data/transport_costs.csv")

    model, open_dc, flow_p_dc, flow_dc_c = build_network_lp(plants, dcs, customers, costs)
    status, total_cost, open_dc_sol, flow_p_dc_sol, flow_dc_c_sol = solve_and_extract(
        model, open_dc, flow_p_dc, flow_dc_c
    )

    print("Status:", status)
    print("Total Cost:", total_cost)

    pd.DataFrame(
        [{"plant_id": k[0], "dc_id": k[1], "flow": v} for k, v in flow_p_dc_sol.items() if v > 0]
    ).to_csv("data/flows_plant_dc.csv", index=False)

    pd.DataFrame(
        [{"dc_id": k[0], "cust_id": k[1], "flow": v} for k, v in flow_dc_c_sol.items() if v > 0]
    ).to_csv("data/flows_dc_cust.csv", index=False)

    pd.DataFrame(
        [{"dc_id": dc, "open": val} for dc, val in open_dc_sol.items()]
    ).to_csv("data/dc_open_decisions.csv", index=False)
