"""Read the team's local data, verify coverage and extend GDP intensity."""

from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent / "data"
YEARS = list(range(2015, 2025))
BASE_YEAR = 2022
ESTIMATE_YEARS = [year for year in YEARS if year > BASE_YEAR]
FOCUS = ["China", "Japan", "United States", "Brazil"]
LOCATIONS = ["World", *FOCUS]
METRICS = ["co2_per_gdp", "co2_per_unit_energy"]
SHARE = "renewables_share_energy"
KEYS = ["iso_code", "year"]
KG_PER_MT = 10**9


def load_data():
    """Load only the columns used in Q3, independent of the working directory."""
    raw = DATA_DIR / "raw"
    co2 = pd.read_csv(raw / "owid-co2-data.csv", usecols=["country", *KEYS, "co2", "gdp", *METRICS])
    energy = pd.read_csv(raw / "owid-energy-data.csv", usecols=[*KEYS, SHARE])
    levels = pd.read_csv(DATA_DIR / "world_bank_gdp_ppp.csv")
    rates = pd.read_csv(DATA_DIR / "real_gdp_growth.csv")
    return co2, energy, levels, rates


def select_sample(co2):
    """Keep countries, territories and the separate world benchmark."""
    period = co2.loc[co2["year"].isin(YEARS)]
    has_iso = period["iso_code"].str.fullmatch(r"[A-Z]{3}", na=False)
    sample = period.loc[has_iso | period["country"].eq("World")].copy()
    sample.loc[sample["country"] == "World", "iso_code"] = "WLD"
    if sample.duplicated(KEYS).any():
        raise ValueError("Duplicate ISO code and year in the CO₂ sample.")

    log = pd.DataFrame([
        ("Select years", "Match the study period", len(co2), len(period)),
        ("Exclude groups", "Keep ISO codes and World only", len(period), len(sample)),
    ], columns=["Step", "Reason", "Rows before", "Rows after"])
    coverage = sample.groupby("year")[["co2", "gdp", *METRICS]].count()
    return sample, log, coverage


def check_history(sample):
    """Verify the Mt-to-kg conversion against OWID's published intensities."""
    history = sample.loc[sample["year"] <= BASE_YEAR].dropna(subset=["co2_per_gdp"])
    calculated = history["co2"] * KG_PER_MT / history["gdp"]
    difference = (calculated.round(3) - history["co2_per_gdp"]).abs()
    focus_diff = difference[history["country"].isin(LOCATIONS)]
    expected = len(LOCATIONS) * (BASE_YEAR - YEARS[0] + 1)
    # The CSV rounds both emissions and intensity to three decimal places.
    if difference.isna().any() or difference.max() > 0.001 + 1e-9:
        raise ValueError("Historical GDP intensities differ beyond rounding precision.")
    if len(focus_diff) != expected or not focus_diff.eq(0).all():
        raise ValueError("Incomplete or inconsistent historical values for the five series.")
    return len(focus_diff), difference.max()


def world_bank_factors(levels):
    """Convert constant-price GDP levels to growth factors relative to 2022."""
    gdp = levels.pivot(index="iso_code", columns="year", values="gdp_ppp_2021")
    if not gdp.gt(0).all().all():
        raise ValueError("Missing or non-positive World Bank GDP.")
    return gdp[ESTIMATE_YEARS].div(gdp[BASE_YEAR], axis=0)


def combine_growth(factors, rates):
    """Compound annual growth rates for economies missing from the World Bank extract."""
    growth_pct = rates.pivot(index="iso_code", columns="year", values="growth_pct")[ESTIMATE_YEARS]
    extra = (1 + growth_pct / 100).cumprod(axis=1)
    growth = pd.concat([factors, extra], verify_integrity=True)
    if not growth.gt(0).all().all():
        raise ValueError("Incomplete or non-positive real GDP growth factors.")
    return growth, growth_pct


def fill_gdp_intensity(sample, growth):
    """Use the local 2011-price baseline and fill only the two missing years."""
    base = sample.loc[sample["year"] == BASE_YEAR].dropna(subset=["co2_per_gdp"])
    baseline = base.set_index("iso_code")["gdp"]
    if set(baseline.index) != set(growth.index) or not baseline.gt(0).all():
        raise ValueError("GDP baselines and growth factors do not match.")

    estimates = growth[ESTIMATE_YEARS].mul(baseline, axis=0).stack().rename("estimated_gdp")
    data = sample.join(estimates, on=KEYS, validate="one_to_one")
    missing = data["co2_per_gdp"].isna() & data["estimated_gdp"].notna()
    data.loc[missing, "co2_per_gdp"] = (
        data.loc[missing, "co2"] * KG_PER_MT / data.loc[missing, "estimated_gdp"]
    )
    published = sample["co2_per_gdp"].notna()
    if not data.loc[published, "co2_per_gdp"].equals(sample.loc[published, "co2_per_gdp"]):
        raise ValueError("An original OWID value changed.")
    if data.loc[missing, "co2_per_gdp"].count() != len(ESTIMATE_YEARS) * len(baseline):
        raise ValueError("The GDP extension did not cover every baseline economy.")
    return data, int(missing.sum())


def match_energy(data, energy):
    """Match each country-year once and keep a balanced panel for both scatter plots."""
    countries = data.loc[data["country"] != "World", ["country", *KEYS, *METRICS]]
    valid_energy = energy.loc[energy["year"].isin(YEARS)].dropna(subset=["iso_code", SHARE])
    matched = countries.merge(valid_energy, on=KEYS, validate="one_to_one")
    complete = matched.dropna(subset=METRICS)
    counts = complete.groupby("iso_code")["year"].transform("size")
    paired = complete.loc[counts == len(YEARS)]
    if not paired[SHARE].between(0, 100).all() or not set(FOCUS).issubset(paired["country"]):
        raise ValueError("Check renewable shares and coverage for the four focus countries.")
    log = pd.DataFrame([
        ("Exclude World", "Avoid double counting", len(data), len(countries)),
        ("Match energy", "Require a renewable share for the same ISO code and year",
         len(countries), len(matched)),
        ("Check intensities", "Require both measures", len(matched), len(complete)),
        ("Check years", "Compare the same ten years", len(complete), len(paired)),
    ], columns=["Step", "Reason", "Rows before", "Rows after"])
    return paired, log
