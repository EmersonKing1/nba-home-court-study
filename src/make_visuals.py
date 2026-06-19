"""
make_visuals.py
---------------
Render the dual-axis chart used on the site and in the README: league-wide
home-court advantage (average home margin) declining while average ticket
prices rise. Styled to match the live site (light theme, blue HCA line,
gray dashed price line).

Output: outputs/killer_visual.png
"""

import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.join(os.path.dirname(__file__), "..", "outputs")

# Palette matched to the website
INK = "#1d1d1f"
MUTED = "#6e6e73"
FAINT = "#86868b"
GRID = "#ededf0"
ACCENT = "#428ad7"   # home-court advantage line
PRICE = "#86868b"    # ticket price line
COVID = "#c7c7cc"


def main():
    t = pd.read_csv(os.path.join(OUT, "league_trend.csv"))
    seasons = t["Season"]

    fig, ax1 = plt.subplots(figsize=(11, 5.2), dpi=130)
    fig.patch.set_facecolor("#ffffff")
    ax1.set_facecolor("#ffffff")

    # Home-court advantage (left axis)
    ax1.plot(seasons, t["Avg_Home_Margin"], color=ACCENT, lw=3,
             marker="o", markersize=5, label="Avg home margin (HCA)", zorder=3)
    ax1.set_ylabel("Avg home margin (points)", color=ACCENT, fontsize=12)
    ax1.set_ylim(0, 3.6)
    ax1.tick_params(axis="y", colors=ACCENT)
    ax1.tick_params(axis="x", colors=MUTED)
    ax1.set_xlabel("Season (start year)", color=MUTED, fontsize=12)

    # Ticket price (right axis)
    ax2 = ax1.twinx()
    ax2.plot(seasons, t["League_Avg_Ticket"], color=PRICE, lw=2,
             marker="o", markersize=5, linestyle=(0, (6, 5)),
             label="Avg ticket price ($)", zorder=2)
    ax2.set_ylabel("League avg ticket price ($)", color=FAINT, fontsize=12)
    ax2.set_ylim(40, 100)
    ax2.tick_params(axis="y", colors=FAINT)

    # 2020 fan-less season marker
    ax1.axvline(2020, color=COVID, lw=1, linestyle=(0, (4, 4)), zorder=1)
    ax1.annotate("2020, no fans", xy=(2020.15, 0.12), color=FAINT, fontsize=9,
                 ha="left", va="bottom")

    # Light horizontal grid, clean spines
    ax1.grid(True, axis="y", color=GRID, linewidth=1)
    ax1.set_axisbelow(True)
    for ax in (ax1, ax2):
        for side in ("top",):
            ax.spines[side].set_visible(False)
        for side in ("left", "right", "bottom"):
            ax.spines[side].set_color(GRID)

    plt.title("NBA home-court advantage fades as ticket prices climb",
              color=INK, fontsize=15, fontweight="bold", pad=16, loc="left")

    # Combined legend
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    leg = ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper right",
                     frameon=True, facecolor="#ffffff", edgecolor="#e8e8ed",
                     fontsize=10)
    for txt in leg.get_texts():
        txt.set_color(MUTED)

    fig.tight_layout()
    out_path = os.path.join(OUT, "killer_visual.png")
    fig.savefig(out_path, facecolor="#ffffff", bbox_inches="tight")
    print(f"Wrote {os.path.relpath(out_path)}")


if __name__ == "__main__":
    main()
