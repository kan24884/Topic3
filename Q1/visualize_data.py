"""Visualization script for Topic 3, Question 1 (Figure 1, all available CSV years).

Generates:
  Q1/outputs/q1_fig1_global_amount_vs_share.png
"""

from __future__ import annotations

from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs"

PALETTE = {
    "fossil": "#C0392B",
    "fossil_dark": "#8E241C",
    "renewables": "#2A9D8F",
    "nuclear": "#718096",
}

SOURCE_LINE = (
    "Source: OWID Energy Dataset (CC BY 4.0); Energy Institute Statistical Review of World Energy (2025), "
    "substitution method."
)

# Font-size offset applied uniformly relative to the initial Figure 1 styling (+5 pt everywhere; +2 pt from prior +3 pt).
FONT_DELTA = 5.0


def apply_style() -> None:
    """Apply clean matplotlib defaults with all font sizes increased by +5 pt."""
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 10.0 + FONT_DELTA,
        "xtick.labelsize": 10.0 + FONT_DELTA,
        "ytick.labelsize": 10.0 + FONT_DELTA,
        "axes.labelsize": 10.5 + FONT_DELTA,
        "axes.titlesize": 11.5 + FONT_DELTA,
        "legend.fontsize": 8.6 + FONT_DELTA,
        "figure.titlesize": 13.0 + FONT_DELTA,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#CBD5E0",
        "axes.linewidth": 0.8,
        "grid.color": "#E2E8F0",
        "grid.linewidth": 0.7,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
    })


def _fmt_signed(val: float, decimals: int = 1, unit: str = "") -> str:
    """Format a signed number with a uniform Unicode minus sign (−)."""
    rounded = round(val, decimals)
    if rounded == 0:
        num_str = f"0.{'0' * decimals}" if decimals > 0 else "0"
        return f"{num_str}{unit}"
    sign = "+" if rounded > 0 else "\u2212"
    return f"{sign}{abs(rounded):.{decimals}f}{unit}"


def _build_xticks(yr_min: int, yr_max: int) -> list[int]:
    """Generate readable x-axis year ticks spanning [yr_min, yr_max]."""
    span = yr_max - yr_min
    step = 10 if span >= 40 else 5
    ticks = list(range(yr_min, yr_max, step))
    if yr_max - ticks[-1] < step * 0.45:
        ticks[-1] = yr_max
    else:
        ticks.append(yr_max)
    return ticks


def plot_fig1_global_amount_vs_share(
    data: dict,
    metrics: dict,
    save_path: Path | None = None,
) -> plt.Figure:
    """Figure 1: Global primary energy share (%) vs. absolute consumption (TWh), all CSV years."""
    apply_style()
    w = data["w_all"]
    yrs = w["year"]
    yr_min = int(data["yr_min"])
    yr_max = int(data["yr_max"])
    span = max(yr_max - yr_min, 1)
    xticks = _build_xticks(yr_min, yr_max)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.8, 6.8), gridspec_kw={"wspace": 0.25})

    # Panel A: Share of global primary energy (%)
    mid_idx = len(yrs) // 2
    mark_idx = sorted({0, mid_idx, len(yrs) - 1})
    ax1.plot(
        yrs, w["fossil_share_energy"],
        color=PALETTE["fossil"], linewidth=2.6, linestyle="-",
        marker="o", markersize=4.5, markevery=mark_idx, label="Fossil share (%)",
    )
    ax1.plot(
        yrs, w["renewables_share_energy"],
        color=PALETTE["renewables"], linewidth=2.6, linestyle="-",
        marker="s", markersize=4.3, markevery=mark_idx, label="Renewables share (%)",
    )
    ax1.plot(
        yrs, w["nuclear_share_energy"],
        color=PALETTE["nuclear"], linewidth=2.1, linestyle="--",
        marker="^", markersize=4.3, markevery=mark_idx, label="Nuclear share (%)",
    )
    ax1.set_title(
        f"A. Share of Global Primary Energy (%, {yr_min}\u2013{yr_max})",
        fontsize=11.5 + FONT_DELTA, fontweight="bold", pad=14, loc="left",
    )
    ax1.set_ylabel("Share (%)", fontsize=10.5 + FONT_DELTA)
    ax1.set_xlabel("Year", fontsize=10.5 + FONT_DELTA)
    ax1.set_xlim(yr_min, yr_max + max(2.2, span * 0.19))
    ax1.set_ylim(0, 104)
    ax1.grid(axis="y", linestyle="--", alpha=0.7)
    ax1.set_xticks(xticks)
    ax1.tick_params(axis="both", labelsize=10.0 + FONT_DELTA)

    fs0, fs1 = float(w.iloc[0]["fossil_share_energy"]), float(w.iloc[-1]["fossil_share_energy"])
    rs0, rs1 = float(w.iloc[0]["renewables_share_energy"]), float(w.iloc[-1]["renewables_share_energy"])
    ns0, ns1 = float(w.iloc[0]["nuclear_share_energy"]), float(w.iloc[-1]["nuclear_share_energy"])

    ax1.text(
        yr_min + span * 0.015, fs0 - 8.2, f"{fs0:.1f}%",
        fontsize=8.6 + FONT_DELTA, fontweight="bold", color=PALETTE["fossil"],
    )
    ax1.text(
        yr_max - span * 0.14, fs1 - 14.5,
        f"{fs1:.1f}%\n({_fmt_signed(fs1 - fs0, 1, ' pp')})",
        fontsize=8.6 + FONT_DELTA, fontweight="bold", color=PALETTE["fossil"], ha="center",
    )
    ax1.text(
        yr_min + span * 0.015, rs0 + 4.8, f"{rs0:.1f}%",
        fontsize=8.6 + FONT_DELTA, fontweight="bold", color=PALETTE["renewables"],
    )
    ax1.text(
        yr_max - span * 0.14, rs1 + 7.2,
        f"{rs1:.1f}%\n({_fmt_signed(rs1 - rs0, 1, ' pp')})",
        fontsize=8.6 + FONT_DELTA, fontweight="bold", color=PALETTE["renewables"], ha="center",
    )
    ax1.text(
        yr_min + span * 0.015, ns0 + 2.0, f"{ns0:.1f}%",
        fontsize=7.8 + FONT_DELTA, fontweight="bold", color="#4A5568",
    )
    ax1.text(
        yr_max + span * 0.02, ns1 + 1.8,
        f"{ns1:.1f}%\n({_fmt_signed(ns1 - ns0, 1, ' pp')})",
        fontsize=8.1 + FONT_DELTA, fontweight="bold", color="#4A5568", va="center",
    )
    ax1.legend(
        loc="center left",
        bbox_to_anchor=(0.02, 0.49),
        frameon=True,
        facecolor="white",
        edgecolor="#E2E8F0",
        fontsize=8.7 + FONT_DELTA,
    )

    # Panel B: Absolute consumption (stacked area + unlabelled fossil boundary highlight)
    ax2.stackplot(
        yrs,
        w["fossil_fuel_consumption"] / 1000,
        w["renewables_consumption"] / 1000,
        w["nuclear_consumption"] / 1000,
        labels=["Fossil fuels", "Renewables", "Nuclear"],
        colors=[PALETTE["fossil"], PALETTE["renewables"], PALETTE["nuclear"]],
        alpha=0.82,
    )
    ax2.plot(
        yrs,
        w["fossil_fuel_consumption"] / 1000,
        color=PALETTE["fossil_dark"],
        linewidth=2.2,
    )
    ax2.set_title(
        f"B. Global Primary Energy Consumption ({yr_min}\u2013{yr_max})",
        fontsize=11.5 + FONT_DELTA, fontweight="bold", pad=14, loc="left",
    )
    ax2.set_ylabel("Primary Energy Consumption (thousand TWh)", fontsize=10.5 + FONT_DELTA)
    ax2.set_xlabel("Year", fontsize=10.5 + FONT_DELTA)
    ax2.set_xlim(yr_min, yr_max)
    t_last_s3 = float(w.iloc[-1]["sum_3_twh"]) / 1000
    t_last_pe = float(w.iloc[-1]["primary_energy_consumption"]) / 1000
    ax2.set_ylim(0, max(218, t_last_s3 * 1.24))
    ax2.grid(axis="y", linestyle="--", alpha=0.7)
    ax2.set_xticks(xticks)
    ax2.tick_params(axis="both", labelsize=10.0 + FONT_DELTA)
    ax2.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))

    f_first = float(w.iloc[0]["fossil_fuel_consumption"]) / 1000
    f_last = float(w.iloc[-1]["fossil_fuel_consumption"]) / 1000
    f_max_idx = w["fossil_fuel_consumption"].idxmax()
    f_peak_yr = int(w.loc[f_max_idx, "year"])
    f_peak_val = float(w.loc[f_max_idx, "fossil_fuel_consumption"]) / 1000
    fos_diff = f_last - f_first
    fos_pct = fos_diff / f_first * 100

    ax2.annotate(
        f"{yr_min}: {f_first:.1f}k TWh",
        xy=(yr_min, f_first),
        xytext=(yr_min + span * 0.05, max(10.0, f_first - 30.0)),
        fontsize=8.3 + FONT_DELTA, fontweight="bold", color=PALETTE["fossil_dark"],
        bbox=dict(boxstyle="round,pad=0.28", fc="white", ec=PALETTE["fossil"], alpha=0.95),
        arrowprops=dict(arrowstyle="->", color=PALETTE["fossil_dark"], lw=1.0),
    )
    fos_change_str = f"{_fmt_signed(fos_diff, 1, 'k TWh')}, {_fmt_signed(fos_pct, 1, '%')}"
    peak_label = (
        f"{yr_max} fossil peak:\n{f_last:.1f}k TWh\n({fos_change_str})"
        if f_peak_yr == yr_max
        else f"{yr_max} fossil: {f_last:.1f}k TWh\n({fos_change_str})\n(peak {f_peak_yr}: {f_peak_val:.1f}k)"
    )
    ax2.annotate(
        peak_label,
        xy=(yr_max, f_last),
        xytext=(yr_min + span * 0.36, 38.0),
        fontsize=8.3 + FONT_DELTA, fontweight="bold", color=PALETTE["fossil_dark"],
        bbox=dict(boxstyle="round,pad=0.32", fc="white", ec=PALETTE["fossil"], alpha=0.95),
        arrowprops=dict(arrowstyle="->", color=PALETTE["fossil_dark"], lw=1.05),
    )
    ax2.annotate(
        f"{yr_max} 3-source sum:\n{t_last_s3:.1f}k TWh*",
        xy=(yr_max, t_last_s3),
        xytext=(yr_min + span * 0.38, 189.0),
        fontsize=8.2 + FONT_DELTA, color="#2D3748", fontweight="bold",
        arrowprops=dict(arrowstyle="->", color="#2D3748", lw=1.0),
    )
    ax2.legend(
        loc="upper left",
        frameon=True,
        facecolor="white",
        edgecolor="#E2E8F0",
        fontsize=8.6 + FONT_DELTA,
    )

    # Suptitle & footer
    if f_peak_yr == yr_max:
        title_txt = (
            f"Global fossil fuel consumption hit a {yr_min}\u2013{yr_max} high of "
            f"{f_last:.1f}k TWh in {yr_max} despite a falling share"
        )
    else:
        title_txt = (
            f"Global fossil fuel consumption reached {f_last:.1f}k TWh in {yr_max} "
            f"({yr_min}\u2013{yr_max}) as its share declined"
        )
    fig.suptitle(title_txt, fontsize=13.0 + FONT_DELTA, fontweight="bold", y=1.02)

    fig.text(
        0.5, -0.095,
        f"{SOURCE_LINE}\n"
        f"*Panel B stacks fossil + renewables + nuclear ({t_last_s3:.1f}k TWh in {yr_max}); "
        f"reported primary_energy_consumption is {t_last_pe:.1f}k TWh "
        f"({yr_min}\u2013{yr_max} gap: {metrics['min_pe_gap_twh']:,.1f}\u2013{metrics['max_pe_gap_twh']:,.1f} TWh, "
        f"{metrics['min_pe_gap_pct']:.2f}%\u2013{metrics['max_pe_gap_pct']:.2f}%).\n"
        f"Changes compare {yr_min} and {yr_max} (unrounded): Panel A shows percentage-point (pp) difference "
        f"in share; Panel B shows absolute (k TWh) & relative (%) change in consumption.",
        ha="center", fontsize=7.9 + FONT_DELTA, color="#4A5568", linespacing=1.35,
    )

    if save_path is not None:
        save_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(save_path, dpi=180, bbox_inches="tight")
    return fig


if __name__ == "__main__":
    import clean_data

    cleaned = clean_data.load_and_clean()
    metrics_ = clean_data.compute_fig1_metrics(cleaned)
    clean_data.save_cleaned_outputs(cleaned)
    out_path = OUTPUT_DIR / "q1_fig1_global_amount_vs_share.png"
    fig_ = plot_fig1_global_amount_vs_share(cleaned, metrics_, out_path)
    plt.close(fig_)
    print(
        f"Generated Figure 1 ({cleaned['yr_min']}-{cleaned['yr_max']}): "
        f"{BASE_DIR.name}/{out_path.relative_to(BASE_DIR).as_posix()}"
    )
