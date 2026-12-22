"""Q2: Load, inspect and clean the team's OWID electricity data."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
START, END = 2015, 2024
CORE = ["electricity_demand", "fossil_electricity"]
METRICS = CORE + ["renewables_electricity", "nuclear_electricity",
                  "electricity_generation", "net_elec_imports"]

def load_data(path=None):
    """Use the existing CSV, in the repository root or data/."""
    if path is None:
        candidates = [ROOT.parent / "owid-energy-data.csv",
              ROOT.parent / "data" / "owid-energy-data.csv"]
        path = next((p for p in candidates if p.is_file()), None)
        if path is None:
            raise FileNotFoundError("Cannot find owid-energy-data.csv")
    df = pd.read_csv(path)
    missing = set(["country", "year", "iso_code"] + METRICS) - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    return df

def inspect_data(df):
    period = df[df["year"].between(START, 2025)]
    missing = pd.DataFrame({
        "Missing values": period[METRICS].isna().sum(),
        "Missing percentage (%)": (period[METRICS].isna().mean() * 100).round(2)
    })
    duplicates = period.duplicated(["country", "year"]).sum()
    coverage = period.groupby("year")[METRICS].count()
    return missing, duplicates, coverage

def clean_data(df):
    """Return a cleaned DataFrame and a cleaning log."""
    log = []
    clean = df[df["year"].between(START, END)].copy()
    log.append(["Select 2015-2024", "2025 has limited data coverage",
                len(df), len(clean)])

    before = len(clean)
    clean = clean[clean["iso_code"].str.fullmatch(r"[A-Z]{3}", na=False)].copy()
    log.append(["Exclude regional aggregates",
                "Compare individual countries and territories", before, len(clean)])

    before = len(clean)
    if clean.duplicated(["country", "year"]).any():
        raise ValueError("Duplicate country-year records require review.")
    log.append(["Check duplicates", "No duplicate country-year records",
                before, len(clean)])

    before = len(clean)
    clean = clean.dropna(subset=CORE).copy()
    log.append(["Remove missing essential values",
                "Both indicators are required for Q2", before, len(clean)])

    for col in CORE:
        if not pd.api.types.is_numeric_dtype(clean[col]) or (clean[col] < 0).any():
            raise ValueError(f"Unexpected values in {col}")

    return clean, pd.DataFrame(
        log, columns=["Step", "Reason", "Rows before", "Rows after"]
    )
