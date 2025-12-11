import pandas as pd


def load_network_data(plants_path, dcs_path, customers_path, transport_costs_path):
    plants = pd.read_csv(plants_path)
    dcs = pd.read_csv(dcs_path)
    customers = pd.read_csv(customers_path)
    costs = pd.read_csv(transport_costs_path)
    return plants, dcs, customers, costs
