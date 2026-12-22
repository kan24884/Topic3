"""Figures for Q3, sized for the content area of the course slide template."""

from io import BytesIO
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import PercentFormatter

from .clean_data import BASE_YEAR, ESTIMATE_YEARS, FOCUS, SHARE, YEARS

OUTPUT_DIR = Path(__file__).resolve().parent / "outputs"
# Match the 11.50 × 4.76 inch content placeholder on the Main layout in Template.pptx.
FIG_SIZE = (16, 6.62)
COLORS = {
    "World": "#20364C",
    "China": "#CC5728",
    "Japan": "#206DB3",
    "United States": "#8052A5",
    "Brazil": "#00816A",
}
INK = COLORS["World"]
WORLD_LINE = dict(color=INK, ls="--", lw=2.4)
ESTIMATE_COLOR = "#FBF0D9"


def _style_axis(ax, *, grid, pad, size, baseline=True):
    ax.tick_params(length=0, pad=pad, colors="#394F63", labelsize=size, labelbottom=True)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color=grid, linewidth=0.9)
    ax.spines[:].set_visible(False)
    if baseline:
        ax.spines["bottom"].set_visible(True)
        ax.spines["bottom"].set_color("#ACBDC9")


def _draw_country_row(axes, country, levels, change, is_gdp, decimals):
    level_ax, trend_ax = axes
    color = COLORS[country]
    series = levels[country]
    world = levels["World"]

    for ax in axes:
        ax.set_xlim(YEARS[0] - 0.75, YEARS[-1] + 0.75)
        ax.set_xticks(YEARS[::3])
        _style_axis(ax, grid="#DAE3EB", pad=5, size=15, baseline=ax is level_ax)
        if is_gdp:
            ax.axvspan(BASE_YEAR + 0.5, YEARS[-1] + 0.75, color=ESTIMATE_COLOR, zorder=0)

    name = country.replace("United States", "United\nStates")
    level_ax.text(-0.34, 0.5, name, transform=level_ax.transAxes,
                  va="center", fontsize=19, weight="bold", color=color)

    level_ax.bar(YEARS, series, width=0.72, color=color)
    level_ax.plot(YEARS, world, **WORLD_LINE)
    level_ax.set_yticks([0, 0.3, 0.6] if is_gdp else [0, 150, 300])
    level_ax.set_ylim(0, 0.74 if is_gdp else 398)

    # Label the first and last bars. Keep the labels clear of the world line.
    for year in (YEARS[0], YEARS[-1]):
        value = series[year]
        above = max(value, world[year])
        if above > value:
            above += 0.05 * level_ax.get_ylim()[1]
            level_ax.vlines(year, value, above, color=color, lw=2, zorder=3)
        background = ESTIMATE_COLOR if is_gdp and year in ESTIMATE_YEARS else "white"
        level_ax.annotate(f"{value:.{decimals}f}", (year, above), xytext=(0, 3),
                          textcoords="offset points", ha="center", va="bottom",
                          color=color, fontsize=16, weight="bold", zorder=4,
                          bbox=dict(facecolor=background, edgecolor="none", pad=0.4))

    trend_ax.plot(YEARS, change["World"], **WORLD_LINE)
    trend_ax.plot(YEARS, change[country], color=color, lw=3, marker="o",
                  markersize=7, markeredgecolor="white", markeredgewidth=1)
    trend_ax.set_yticks([-20, -10, 0] if is_gdp else [-15, -10, -5, 0])
    trend_ax.set_ylim((-28, 2) if is_gdp else (-18, 1.5))
    trend_ax.yaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))
    final_change = change[country].iloc[-1]
    trend_ax.text(1.005, final_change, f"{final_change:+.1f}%", va="center",
                  transform=trend_ax.get_yaxis_transform(), fontsize=18, color=color, weight="bold")


def annual_chart(annual, changes, metric, unit, decimals):
    """Compare annual intensities and percentage changes against the world series."""
    levels, change = annual[metric], changes[metric]
    is_gdp = metric == "co2_per_gdp"
    fig, axes = plt.subplots(len(FOCUS), 2, figsize=FIG_SIZE, sharex=True,
                             sharey="col", facecolor="white")
    fig.subplots_adjust(left=0.14, right=0.918, top=0.895, bottom=0.06,
                        hspace=0.48, wspace=0.20)

    for row, country in zip(axes, FOCUS):
        _draw_country_row(row, country, levels, change, is_gdp, decimals)

    keys = [
        Patch(facecolor=INK, label=unit),
        Line2D([], [], color=INK, lw=3, marker="o", label=f"Change since {YEARS[0]}"),
        Line2D([], [], **WORLD_LINE, label="World"),
    ]
    if is_gdp:
        period = f"{ESTIMATE_YEARS[0]}–{ESTIMATE_YEARS[-1]}"
        keys.append(Patch(facecolor=ESTIMATE_COLOR, edgecolor="#D9BC82", label=f"{period} estimates"))
    fig.legend(handles=keys, ncol=len(keys), loc="upper center", bbox_to_anchor=(0.5, 1.0),
               fontsize=16, labelcolor=INK, frameon=False, handlelength=1.8,
               handletextpad=0.6, columnspacing=2.4, borderaxespad=0)
    return fig


def plot_renewables(points, correlations, metric, ylabel, offsets):
    """Plot country means, their linear fit and labels for the four focus countries."""
    fig, ax = plt.subplots(figsize=FIG_SIZE, facecolor="white")
    fig.subplots_adjust(left=0.106, right=0.98, bottom=0.17, top=0.96)
    x, y = points[SHARE], points[metric]
    others = points.drop(index=FOCUS)
    ax.scatter(others[SHARE], others[metric], s=104, color="#7798B1", alpha=0.82,
               edgecolors="white", linewidths=0.85, zorder=2,
               label=f"{YEARS[0]}–{YEARS[-1]} means ({len(points)} countries and territories)")

    fit = np.polyfit(x, y, deg=1)
    span = [x.min(), x.max()]
    ax.plot(span, np.polyval(fit, span), ls="--", lw=2.5, color=INK,
            label=f"Linear fit  ·  Pearson r = {correlations[metric]:.2f}", zorder=1)

    # Offsets adjust label placement only. All point positions come from the data.
    for country in FOCUS:
        color = COLORS[country]
        xy = (x[country], y[country])
        ax.scatter(*xy, s=190, color=color, edgecolors="white", linewidths=1.6, zorder=4)
        ax.annotate(country, xy, xytext=offsets[country], textcoords="offset points",
                    fontsize=17, weight="bold", color=color, ha="left", va="center",
                    arrowprops=dict(arrowstyle="-", lw=1.7, color=color, shrinkB=8),
                    zorder=3)

    ax.set_xlim(-1.5, 85)
    ax.set_xticks(range(0, 81, 10))
    ax.xaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))
    ax.set_ylim(0, y.max() * 1.07)
    ax.set_xlabel("Share of primary energy consumption from renewables", fontsize=19, color=INK, labelpad=12)
    ax.set_ylabel(ylabel, fontsize=17, color=INK, labelpad=13)
    _style_axis(ax, grid="#DFE7ED", pad=8, size=16)
    ax.legend(loc="upper right", facecolor="white", edgecolor="none", framealpha=1,
              labelcolor=INK, fontsize=16, labelspacing=0.8)
    return fig


def save_chart(fig, name):
    """Write the 300 dpi figure and return a 100 dpi PNG for notebook display."""
    preview = BytesIO()
    try:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        with plt.rc_context({"savefig.bbox": None}):
            fig.savefig(OUTPUT_DIR / f"q3_{name}.png", dpi=300, facecolor="white")
            fig.savefig(preview, format="png", dpi=100, facecolor="white")
        return preview.getvalue()
    finally:
        plt.close(fig)
