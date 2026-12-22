"""Q2: Compare countries and decompose electricity demand changes."""
import pandas as pd
from q2_clean_data import START, END, CORE, METRICS

CASES = ["China", "Japan", "United States", "Brazil"]

def compare_countries(clean):
    """Compare entities with valid data at both endpoints."""
    start = clean[clean["year"] == START].set_index("country")
    end = clean[clean["year"] == END].set_index("country")
    common = start.index.intersection(end.index)
    result = pd.DataFrame(index=common)
    result.index.name = "country"

    for metric in CORE:
        a, b = f"{metric}_{START}", f"{metric}_{END}"
        result[a], result[b] = start.loc[common, metric], end.loc[common, metric]
        result[f"{metric}_change"] = result[b] - result[a]
        # A zero baseline has no defined percentage change.
        result[f"{metric}_change_pct"] = (
            result[f"{metric}_change"] / result[a].where(result[a] != 0) * 100
        )

    up = result["electricity_demand_change"] > 0
    down = result["fossil_electricity_change"] < 0
    result["q2_result"] = "Other"
    result.loc[up & down, "q2_result"] = "Demand up, fossil down"
    result.loc[up & ~down, "q2_result"] = "Demand up, fossil not down"
    result.loc[~up & down, "q2_result"] = "Fossil down, demand not up"
    successful = result[up & down].sort_values("fossil_electricity_change")
    return result, successful

def inspect_case_data(clean):
    """Include absent country-year records in the missing-value check."""
    index = pd.MultiIndex.from_product(
        [CASES, range(START, END + 1)], names=["country", "year"]
    )
    annual = clean.set_index(["country", "year"]).reindex(index)[METRICS]
    missing = annual.isna().groupby(level="country").sum()
    endpoints = annual.reset_index()
    endpoints = endpoints[endpoints["year"].isin([START, END])]
    return missing, endpoints

def calculate_contribution(clean):
    start = clean[clean["year"] == START].set_index("country")
    end = clean[clean["year"] == END].set_index("country")
    result = pd.DataFrame(index=CASES)
    result.index.name = "country"

    for metric in METRICS:
        result[f"{metric}_{START}"] = start.loc[CASES, metric]
        result[f"{metric}_{END}"] = end.loc[CASES, metric]
        result[f"{metric}_change"] = (
            result[f"{metric}_{END}"] - result[f"{metric}_{START}"]
        )

    if result.isna().any().any():
        raise ValueError("Missing case-study endpoint data require review.")

    result["generation_balance_check"] = (
        result["electricity_generation_change"]
        - result["fossil_electricity_change"]
        - result["renewables_electricity_change"]
        - result["nuclear_electricity_change"]
    )
    result["demand_balance_check"] = (
        result["electricity_demand_change"]
        - result["electricity_generation_change"]
        - result["net_elec_imports_change"]
    )
    return result
