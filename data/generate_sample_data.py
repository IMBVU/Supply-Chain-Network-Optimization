import os
import pandas as pd
import numpy as np

np.random.seed(42)


def generate_plants():
    return pd.DataFrame({
        "plant_id": ["P1", "P2"],
        "capacity": [5000, 4000],
    })


def generate_dcs():
    return pd.DataFrame({
        "dc_id": ["DC1", "DC2", "DC3"],
        "fixed_cost": [20000, 18000, 15000],
    })


def generate_customers():
    return pd.DataFrame({
        "cust_id": ["C1", "C2", "C3", "C4"],
        "demand": [1500, 1200, 1800, 1300],
    })


def generate_transport_costs(plants, dcs, customers):
    rows = []

    for p in plants["plant_id"]:
        for d in dcs["dc_id"]:
            cost = np.random.uniform(1.0, 3.0)
            rows.append({
                "source_type": "plant",
                "source_id": p,
                "dest_type": "dc",
                "dest_id": d,
                "unit_cost": round(cost, 2),
            })

    for d in dcs["dc_id"]:
        for c in customers["cust_id"]:
            cost = np.random.uniform(2.0, 5.0)
            rows.append({
                "source_type": "dc",
                "source_id": d,
                "dest_type": "customer",
                "dest_id": c,
                "unit_cost": round(cost, 2),
            })

    return pd.DataFrame(rows)


if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)

    plants = generate_plants()
    dcs = generate_dcs()
    customers = generate_customers()
    costs = generate_transport_costs(plants, dcs, customers)

    plants.to_csv("data/plants.csv", index=False)
    dcs.to_csv("data/dcs.csv", index=False)
    customers.to_csv("data/customers.csv", index=False)
    costs.to_csv("data/transport_costs.csv", index=False)

    print("Generated plants.csv, dcs.csv, customers.csv, transport_costs.csv")
