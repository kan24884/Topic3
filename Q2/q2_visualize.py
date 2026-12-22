"""Q2: Four reproducible figures for the energy transition project."""
from pathlib import Path
import matplotlib.pyplot as plt
from q2_clean_data import ROOT, START, END
from q2_analysis import CASES

OUTPUT_DIR = ROOT / "outputs" / "run"
BLUE, ORANGE, GREEN, PURPLE, GREY = (
    "#548DC5", "#D68B49", "#329D78", "#9278BB", "#9CA3AF"
)
SOURCE = "Source: Our World in Data (team CSV snapshot)"
PERIOD = f"{START}-{END}"

def finish(fig, filename, output_dir, note="", rect=(0, 0.05, 1, 0.95)):
    folder = Path(output_dir)
    folder.mkdir(parents=True, exist_ok=True)
    fig.text(0.5, 0.015, SOURCE + note, ha="center", fontsize=10, color="gray")
    fig.tight_layout(rect=rect)
    fig.savefig(folder / filename, dpi=300, bbox_inches="tight")
    return fig

def plot_global_transition(comparison, successful, output_dir=OUTPUT_DIR):
    fig, ax = plt.subplots(figsize=(12, 8))
    x, y = "electricity_demand_change", "fossil_electricity_change"
    other = comparison[~comparison.index.isin(successful.index)]
    ax.scatter(other[x], other[y], color=GREY, alpha=0.6, s=35,
               label="Other countries and territories")
    ax.scatter(successful[x], successful[y], color=GREEN, alpha=0.8, s=45,
               label=f"Demand up, fossil down ({len(successful)})")
    offsets = {"China": (-10, -16), "Japan": (10, 10),
               "United States": (10, 10), "Brazil": (10, 10)}
    for country in CASES:
        row = comparison.loc[country]
        ax.scatter(row[x], row[y], s=110, edgecolor="black", zorder=5,
                   color=GREEN if country in successful.index else ORANGE)
        ax.annotate(country, (row[x], row[y]), xytext=offsets[country],
                    textcoords="offset points", fontsize=11, fontweight="bold",
                    ha="right" if country == "China" else "left")
    ax.axhline(0, color="black", linestyle="--", alpha=0.5)
    ax.axvline(0, color="black", linestyle="--", alpha=0.5)
    ax.set_xscale("symlog", linthresh=10)
    ax.set_yscale("symlog", linthresh=10)
    ax.margins(x=0.10, y=0.15)
    ax.set_xlabel("Change in electricity demand (TWh)")
    ax.set_ylabel("Change in fossil fuel generation (TWh)")
    ax.set_title(
        f"{len(successful)} of {len(comparison)} countries and territories "
        "reduced fossil generation\n"
        f"while electricity demand increased ({PERIOD})",
        fontsize=15, fontweight="bold")
    ax.legend(loc="upper left")
    ax.grid(True, alpha=0.15)
    return finish(fig, "q2_global_transition.png", output_dir,
                  " | Symmetric logarithmic axes", (0, 0.04, 1, 1))

def plot_country_comparison(comparison, output_dir=OUTPUT_DIR):
    case = comparison.loc[CASES]
    fig, ax = plt.subplots(figsize=(10, 6))
    x, width = list(range(len(CASES))), 0.32
    demand = ax.bar([i - width / 2 for i in x],
                    case["electricity_demand_change_pct"], width,
                    label="Electricity demand", color=BLUE)
    fossil = ax.bar([i + width / 2 for i in x],
                    case["fossil_electricity_change_pct"], width,
                    label="Fossil fuel generation", color=ORANGE)
    ax.bar_label(demand, fmt="%+.1f%%", padding=4)
    ax.bar_label(fossil, fmt="%+.1f%%", padding=4)
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels(CASES)
    ax.set_ylabel("Percentage change (%)")
    ax.set_title(f"Four Countries, Different Energy Transition Paths\n({PERIOD})",
                 fontsize=15, fontweight="bold")
    ax.legend()
    ax.grid(axis="y", alpha=0.2)
    ax.set_axisbelow(True)
    ax.margins(y=0.18)
    return finish(fig, "q2_country_comparison.png", output_dir, rect=(0, 0.04, 1, 1))

def plot_electricity_trends(clean, output_dir=OUTPUT_DIR):
    fig, axes = plt.subplots(2, 2, figsize=(12, 8), sharex=True)
    series = [
        ("electricity_demand", "Electricity demand", BLUE, "--"),
        ("fossil_electricity", "Fossil fuels", ORANGE, "-"),
        ("renewables_electricity", "Renewables", GREEN, "-"),
        ("nuclear_electricity", "Nuclear", PURPLE, "-"),
    ]
    for ax, country in zip(axes.flat, CASES):
        annual = (clean[clean["country"] == country]
                  .set_index("year").reindex(range(START, END + 1)))
        for metric, label, color, style in series:
            ax.plot(annual.index, annual[metric], label=label,
                    color=color, linestyle=style, linewidth=2.5)
        ax.set_title(country, fontsize=14, fontweight="bold")
        ax.set_ylabel("Electricity (TWh)")
        ax.set_xticks([2015, 2018, 2021, 2024])
        ax.set_ylim(bottom=0)
        ax.grid(True, alpha=0.2)
    fig.suptitle("Renewable Electricity Generation Increased in All Four Countries,\n"
                 "but Fossil Fuel Trends Differed", fontsize=16, fontweight="bold")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center",
               bbox_to_anchor=(0.5, 0.045), ncol=4, frameon=False)
    return finish(fig, "q2_electricity_trends.png", output_dir,
                  " | Different y-axis scales for each country", (0, 0.10, 1, 0.90))

def plot_energy_contribution(contribution, output_dir=OUTPUT_DIR):
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    components = ["renewables_electricity_change", "nuclear_electricity_change",
                  "fossil_electricity_change", "net_elec_imports_change"]
    labels = ["Renewables", "Nuclear", "Fossil fuels", "Net imports", "Demand"]
    colors = [GREEN, PURPLE, ORANGE, GREY]
    for ax, country in zip(axes.flat, CASES):
        values = contribution.loc[country, components].tolist()
        total = contribution.loc[country, "electricity_demand_change"]
        if abs(sum(values) - total) > 0.05:
            raise ValueError(f"Electricity balance requires review: {country}")
        cumulative, levels = 0, [0, total]
        for i, value in enumerate(values):
            next_value = cumulative + value
            levels.append(next_value)
            ax.bar(i, abs(value), bottom=min(cumulative, next_value),
                   color=colors[i], width=0.65)
            ax.plot([i + 0.325, i + 0.675], [next_value, next_value],
                    color="gray", linestyle="--", linewidth=1)
            ax.annotate(f"{value:+,.1f}", (i, max(cumulative, next_value)),
                        xytext=(0, 6), textcoords="offset points",
                        ha="center", fontsize=10)
            cumulative = next_value
        ax.bar(4, total, color=BLUE, width=0.65)
        ax.annotate(f"{total:+,.1f}", (4, max(total, 0)),
                    xytext=(0, 6), textcoords="offset points",
                    ha="center", fontsize=11, fontweight="bold")
        # Include the entire negative Japan demand bar with some padding.
        low, high = min(levels), max(levels)
        span = max(high - low, 1.0)
        ax.set_ylim(low - 0.12 * span if low < 0 else 0, high + 0.18 * span)
        ax.axhline(0, color="black", linewidth=0.8)
        ax.set_xticks(range(5))
        ax.set_xticklabels(labels, fontsize=10)
        ax.set_title(country, fontsize=15, fontweight="bold")
        ax.set_ylabel("Change in electricity (TWh)")
        ax.grid(axis="y", alpha=0.15)
        ax.set_axisbelow(True)
    fig.suptitle("Renewable Generation Rose in All Four Countries,\n"
                 "but Other Supply Changes Also Mattered",
                 fontsize=17, fontweight="bold")
    return finish(fig, "q2_energy_contribution.png", output_dir,
                  f" | {PERIOD} | Different y-axis scales", (0, 0.05, 1, 0.92))
