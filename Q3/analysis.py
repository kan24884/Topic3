"""Compare changes over time and associations across countries."""

import pandas as pd

from .clean_data import BASE_YEAR, LOCATIONS, METRICS, SHARE, YEARS


def annual_comparison(data):
    """Return the five annual series, changes since 2015, and a comparison table."""
    panel = data.pivot(index="year", columns="country", values=METRICS).loc[YEARS]
    annual, changes, tables = {}, {}, {}
    labels = {
        "co2_per_gdp": "GDP intensity (kg CO₂/Int$)",
        "co2_per_unit_energy": "Energy intensity (g CO₂/kWh)",
    }
    for metric in METRICS:
        values = panel[metric][LOCATIONS]
        if values.isna().any().any() or values.iloc[0].eq(0).any():
            raise ValueError(f"Missing observations or zero initial value for {metric}.")
        annual[metric] = values
        changes[metric] = (values / values.iloc[0] - 1) * 100

        # Each country needs ten observations to enter the ranking. World is a benchmark.
        means = panel[metric].dropna(axis=1).mean()
        ranks = means.drop("World").rank(ascending=False, method="min").astype("Int64")
        tables[labels[metric]] = pd.DataFrame({
            "Ten-year mean": means,
            "Change (%)": changes[metric].iloc[-1],
            "Rank": ranks,
        }, index=LOCATIONS)
    return annual, changes, pd.concat(tables, axis=1)


def renewable_comparison(paired):
    """Calculate correlations between country means, with each country weighted equally."""
    points = paired.groupby("country")[[SHARE, *METRICS]].mean()
    if len(paired) != len(points) * len(YEARS):
        raise ValueError("Expected one complete series per country.")
    correlations = points[METRICS].corrwith(points[SHARE])

    # Check the GDP relationship without the two estimated years.
    published = paired.loc[paired["year"] <= BASE_YEAR]
    early = published.groupby("country")[[SHARE, "co2_per_gdp"]].mean()
    early_r = early[SHARE].corr(early["co2_per_gdp"])
    return points, correlations, early_r
