"""Data loading, cleaning, and verification for Topic 3, Question 1 (Figure 1).

Scope:
  Global primary energy consumption (World series only).
  Dynamically extracts ALL years available (non-null) in the raw OWID CSV
  for the columns required by Figure 1.

Dataset: Our World in Data Energy Dataset (`Q1/data/raw/owid-energy-data.csv`)
Codebook: `Q1/data/raw/owid-energy-codebook.csv`
Licence: CC BY 4.0 (https://github.com/owid/energy-data)
"""

from __future__ import annotations

from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
INPUT_CSV = RAW_DATA_DIR / "owid-energy-data.csv"

FIG1_REQUIRED_COLS = [
    "primary_energy_consumption",
    "fossil_fuel_consumption",
    "renewables_consumption",
    "nuclear_consumption",
    "fossil_share_energy",
    "renewables_share_energy",
    "nuclear_share_energy",
]

WORLD_EXPORT_COLS = ["year"] + FIG1_REQUIRED_COLS + [
    "sum_3_twh",
    "gap_pe_minus_sum3_twh",
    "gap_pe_minus_sum3_pct",
]


def load_and_clean(input_csv: Path = INPUT_CSV) -> dict:
    """Load raw OWID CSV, isolate World, and keep every non-null year for Figure 1."""
    if not input_csv.exists():
        raise FileNotFoundError(
            f"Dataset not found: {input_csv}. Place owid-energy-data.csv inside Q1/data/raw/."
        )

    log_rows: list[dict] = []

    df_raw = pd.read_csv(input_csv)
    raw_rows, raw_cols = df_raw.shape
    log_rows.append({
        "step": "1. Load raw CSV",
        "reason": "Inspect original dataset dimensions before filtering",
        "rows_before": raw_rows,
        "rows_after": raw_rows,
        "notes": (
            f"{raw_cols} columns; years {int(df_raw['year'].min())}-{int(df_raw['year'].max())}; "
            f"{df_raw['country'].nunique()} unique country/aggregate names"
        ),
    })

    df_aggregates = df_raw[df_raw["iso_code"].isna()].copy()
    log_rows.append({
        "step": "2. Separate aggregates (iso_code is NaN)",
        "reason": "Avoid mixing regional/group aggregates with individual countries",
        "rows_before": raw_rows,
        "rows_after": len(df_aggregates),
        "notes": (
            f"Aggregates/World: {len(df_aggregates)} rows "
            f"({df_aggregates['country'].nunique()} names)"
        ),
    })

    df_world = (
        df_aggregates[df_aggregates["country"] == "World"]
        .sort_values("year")
        .reset_index(drop=True)
        .copy()
    )
    log_rows.append({
        "step": "3. Extract World series",
        "reason": "Figure 1 analyzes global primary energy consumption",
        "rows_before": len(df_aggregates),
        "rows_after": len(df_world),
        "notes": f"World years {int(df_world['year'].min())}-{int(df_world['year'].max())}",
    })

    dup_world = int(df_world.duplicated(subset=["year"]).sum())
    df_world = df_world.drop_duplicates(subset=["year"]).reset_index(drop=True)
    log_rows.append({
        "step": "4. Check duplicates",
        "reason": "Ensure at most one row per year in World series",
        "rows_before": len(df_world) + dup_world,
        "rows_after": len(df_world),
        "notes": f"World (year) duplicates removed: {dup_world}",
    })

    w_selected = df_world[["year"] + FIG1_REQUIRED_COLS].copy()
    rows_before_drop = len(w_selected)
    w_all = w_selected.dropna(subset=FIG1_REQUIRED_COLS).sort_values("year").reset_index(drop=True)

    if w_all.empty:
        raise ValueError("No World rows contain complete non-null values for Figure 1 columns.")

    yr_min = int(w_all["year"].min())
    yr_max = int(w_all["year"].max())
    expected_years = set(range(yr_min, yr_max + 1))
    missing_years = sorted(expected_years - set(w_all["year"].astype(int)))
    dropped_rows = rows_before_drop - len(w_all)

    log_rows.append({
        "step": "5. Select Figure 1 columns & keep all complete years",
        "reason": "Plot every year available in the raw CSV without a hard-coded year filter",
        "rows_before": rows_before_drop,
        "rows_after": len(w_all),
        "notes": (
            f"Kept {len(FIG1_REQUIRED_COLS)} columns; available years: {yr_min}-{yr_max} "
            f"({len(w_all)} rows); dropped {dropped_rows} rows with NaN; "
            f"missing interior years: {missing_years}"
        ),
    })

    w_all["sum_3_twh"] = (
        w_all["fossil_fuel_consumption"]
        + w_all["renewables_consumption"]
        + w_all["nuclear_consumption"]
    )
    w_all["gap_pe_minus_sum3_twh"] = (
        w_all["primary_energy_consumption"] - w_all["sum_3_twh"]
    )
    w_all["gap_pe_minus_sum3_pct"] = (
        w_all["gap_pe_minus_sum3_twh"] / w_all["primary_energy_consumption"] * 100
    )

    return {
        "df_raw_shape": (raw_rows, raw_cols),
        "w_all": w_all,
        "yr_min": yr_min,
        "yr_max": yr_max,
        "missing_years": missing_years,
        "cleaning_log": pd.DataFrame(log_rows),
    }


def compute_fig1_metrics(data: dict) -> dict:
    """Compute share consistency checks and reporting-gap stats for Figure 1."""
    w = data["w_all"]

    calc_fos_share = w["fossil_fuel_consumption"] / w["sum_3_twh"] * 100
    calc_ren_share = w["renewables_consumption"] / w["sum_3_twh"] * 100
    calc_nuc_share = w["nuclear_consumption"] / w["sum_3_twh"] * 100

    gap_twh_min_idx = w["gap_pe_minus_sum3_twh"].idxmin()
    gap_twh_max_idx = w["gap_pe_minus_sum3_twh"].idxmax()
    gap_pct_min_idx = w["gap_pe_minus_sum3_pct"].idxmin()
    gap_pct_max_idx = w["gap_pe_minus_sum3_pct"].idxmax()

    return {
        "max_fos_share_diff_pp": float((w["fossil_share_energy"] - calc_fos_share).abs().max()),
        "max_ren_share_diff_pp": float((w["renewables_share_energy"] - calc_ren_share).abs().max()),
        "max_nuc_share_diff_pp": float((w["nuclear_share_energy"] - calc_nuc_share).abs().max()),
        "max_share_sum_diff_pp": float(
            (w["fossil_share_energy"] + w["renewables_share_energy"] + w["nuclear_share_energy"] - 100.0)
            .abs()
            .max()
        ),
        "min_pe_gap_twh": float(w.loc[gap_twh_min_idx, "gap_pe_minus_sum3_twh"]),
        "min_pe_gap_twh_year": int(w.loc[gap_twh_min_idx, "year"]),
        "max_pe_gap_twh": float(w.loc[gap_twh_max_idx, "gap_pe_minus_sum3_twh"]),
        "max_pe_gap_twh_year": int(w.loc[gap_twh_max_idx, "year"]),
        "min_pe_gap_pct": float(w.loc[gap_pct_min_idx, "gap_pe_minus_sum3_pct"]),
        "min_pe_gap_pct_year": int(w.loc[gap_pct_min_idx, "year"]),
        "max_pe_gap_pct": float(w.loc[gap_pct_max_idx, "gap_pe_minus_sum3_pct"]),
        "max_pe_gap_pct_year": int(w.loc[gap_pct_max_idx, "year"]),
    }


def save_cleaned_outputs(
    data: dict,
    processed_dir: Path = PROCESSED_DATA_DIR,
) -> list[Path]:
    """Export cleaning log and tidy all-years World table into Q1/data/processed/."""
    processed_dir.mkdir(parents=True, exist_ok=True)
    p_log = processed_dir / "cleaning_log_q1.csv"
    p_world = processed_dir / f"q1_world_primary_energy_{data['yr_min']}_{data['yr_max']}.csv"

    data["cleaning_log"].to_csv(p_log, index=False, encoding="utf-8")
    data["w_all"][WORLD_EXPORT_COLS].to_csv(p_world, index=False, encoding="utf-8")
    return [p_log, p_world]


if __name__ == "__main__":
    cleaned = load_and_clean()
    metrics_ = compute_fig1_metrics(cleaned)
    saved = save_cleaned_outputs(cleaned)
    print("=== Cleaning Log ===")
    print(cleaned["cleaning_log"].to_string(index=False))
    print(f"\nAvailable years for Figure 1: {cleaned['yr_min']}-{cleaned['yr_max']} (n={len(cleaned['w_all'])})")
    print(
        f"PE - sum3 gap (TWh): {metrics_['min_pe_gap_twh']:,.1f} ({metrics_['min_pe_gap_twh_year']}) "
        f"to {metrics_['max_pe_gap_twh']:,.1f} ({metrics_['max_pe_gap_twh_year']})"
    )
    print(
        f"PE - sum3 gap (%):   {metrics_['min_pe_gap_pct']:.2f}% ({metrics_['min_pe_gap_pct_year']}) "
        f"to {metrics_['max_pe_gap_pct']:.2f}% ({metrics_['max_pe_gap_pct_year']})"
    )
    print("\nSaved files:")
    for path in saved:
        print(f"  - {BASE_DIR.name}/{path.relative_to(BASE_DIR).as_posix()}")
