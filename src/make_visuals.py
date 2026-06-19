"""
make_visuals.py
---------------
Render the "killer visual": dual-axis chart of league-wide Home-Court
Advantage (avg home margin) declining while average ticket prices rise.

Output: outputs/killer_visual.png
"""

import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.join(os.path.dirname(__file__), "..", "outputs")


def main():
    t = pd.read_csv(os.path.join(OUT, "league_trend.csv"))
    seasons = t["Season"]

    fig, ax1 = plt.subplots(figsize=(11, 6), dpi=130)
    fig.patch.set_facecolor("#0d1117")
    ax1.set_facecolor("#0d1117")

    c_hca = "#f97316"   # orange
    c_price = "#38bdf8"  # blue

    ax1.plot(seasons, t["Avg_Home_Margin"], color=c_hca, lw=3,
             marker="o", label="Avg Home Margin (HCA)")
    ax1.set_ylabel("Avg Home Margin (points)", color=c_hca, fontsize=12)
    ax1.tick_params(axis="y", colors=c_hca)
    ax1.tick_params(axis="x", colors="#c9d1d9")
    ax1.set_xlabel("Season (start year)", color="#c9d1d9", fontsize=12)

    ax2 = ax1.twinx()
    ax2.plot(seasons, t["League_Avg_Ticket"], color=c_price, lw=3,
             marker="s", linestyle="--", label="Avg Ticket Price ($)")
    ax2.set_ylabel("League Avg Ticket Price ($)", color=c_price, fontsize=12)
    ax2.tick_params(axis="y", colors=c_price)

    for spine in ax1.spines.values():
        spine.set_color("#30363d")
    for spine in ax2.spines.values():
        spine.set_color("#30363d")

    plt.title("NBA: Home-Court Advantage Decays as Ticket Prices Climb\n"
              "(16,659 real games, 2010-2023)",
              color="#f0f6fc", fontsize=14, pad=16)

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    leg = ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper center",
                     facecolor="#161b22", edgecolor="#30363d", framealpha=1)
    for txt in leg.get_texts():
        txt.set_color("#c9d1d9")

    ax1.grid(True, color="#21262d", linestyle="-", linewidth=0.6)
    fig.tight_layout()

    out_path = os.path.join(OUT, "killer_visual.png")
    fig.savefig(out_path, facecolor="#0d1117", bbox_inches="tight")
    print(f"Wrote {os.path.relpath(out_path)}")


if __name__ == "__main__":
    main()
