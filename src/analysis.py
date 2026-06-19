"""
analysis.py
-----------
Run the econometric models on the real game panel and write results that the
website and README consume.

Models (all with heteroskedasticity-robust standard errors):
    Model 1  Baseline OLS    Home_Margin ~ Ticket_Price + Away_WinPct
    Model 2  Fixed Effects   + Team FE + Year FE (within estimator)
    Model 3  Endogeneity fix swap Ticket_Price -> Prev_Season_Price (lagged IV
             logic: pre-determined price can't be driven by this season's wins)

Also emits the league-level time series for the "killer visual":
    league-wide mean Home_Margin per season vs. real league-avg ticket price.

Outputs (outputs/):
    league_trend.csv
    model_results.json
    regression_table.txt
"""

import os
import json
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from linearmodels.panel import PanelOLS

PROC = os.path.join(os.path.dirname(__file__), "..", "data", "processed")
OUT = os.path.join(os.path.dirname(__file__), "..", "outputs")


def league_trend(df: pd.DataFrame) -> pd.DataFrame:
    t = df.groupby("Season").agg(
        Avg_Home_Margin=("Home_Margin", "mean"),
        Home_Win_Pct=("Home_Win", "mean"),
        League_Avg_Ticket=("League_Avg_Ticket", "first"),
        Games=("GAME_ID", "count"),
    ).reset_index()
    return t


def fmt(coef, se, p):
    stars = "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.10 else ""
    return f"{coef:+.4f}{stars} (SE {se:.4f}, p={p:.3g})"


def main():
    os.makedirs(OUT, exist_ok=True)
    df = pd.read_csv(os.path.join(PROC, "panel.csv"))

    results = {}

    # ----- League trend (for the killer visual) -----
    trend = league_trend(df)
    trend.to_csv(os.path.join(OUT, "league_trend.csv"), index=False)

    # Correlation: league avg ticket price vs league avg home margin
    corr = trend["League_Avg_Ticket"].corr(trend["Avg_Home_Margin"])
    # Simple slope of HCA over time (margin per season)
    slope = np.polyfit(trend["Season"], trend["Avg_Home_Margin"], 1)[0]
    results["league"] = {
        "corr_price_vs_margin": round(float(corr), 4),
        "hca_slope_per_season": round(float(slope), 4),
        "margin_2010": round(float(
            trend.loc[trend.Season == trend.Season.min(),
                      "Avg_Home_Margin"].iloc[0]), 3),
        "margin_latest": round(float(
            trend.loc[trend.Season == trend.Season.max(),
                      "Avg_Home_Margin"].iloc[0]), 3),
        "homewin_2010": round(float(
            trend.loc[trend.Season == trend.Season.min(),
                      "Home_Win_Pct"].iloc[0]), 4),
        "homewin_latest": round(float(
            trend.loc[trend.Season == trend.Season.max(),
                      "Home_Win_Pct"].iloc[0]), 4),
    }

    # ----- Model 1: Baseline OLS, robust (HC1) SEs -----
    m1 = smf.ols("Home_Margin ~ Ticket_Price + Away_WinPct", data=df).fit(
        cov_type="HC1"
    )
    results["model1"] = {
        "name": "Baseline OLS (robust SE)",
        "n": int(m1.nobs),
        "r2": round(float(m1.rsquared), 4),
        "ticket_coef": round(float(m1.params["Ticket_Price"]), 5),
        "ticket_se": round(float(m1.bse["Ticket_Price"]), 5),
        "ticket_p": float(m1.pvalues["Ticket_Price"]),
        "oppq_coef": round(float(m1.params["Away_WinPct"]), 4),
        "oppq_p": float(m1.pvalues["Away_WinPct"]),
    }

    # ----- Model 2: Team FE + Year FE (within), clustered-robust SEs -----
    pdf = df.dropna(subset=["Ticket_Price", "Away_WinPct"]).copy()
    pdf = pdf.set_index(["Home_Team", "Season"])
    m2 = PanelOLS.from_formula(
        "Home_Margin ~ Ticket_Price + Away_WinPct + EntityEffects + TimeEffects",
        data=pdf,
    ).fit(cov_type="robust")
    results["model2"] = {
        "name": "Team FE + Year FE (robust SE)",
        "n": int(m2.nobs),
        "r2_within": round(float(m2.rsquared_within), 4),
        "ticket_coef": round(float(m2.params["Ticket_Price"]), 5),
        "ticket_se": round(float(m2.std_errors["Ticket_Price"]), 5),
        "ticket_p": float(m2.pvalues["Ticket_Price"]),
        "oppq_coef": round(float(m2.params["Away_WinPct"]), 4),
        "oppq_p": float(m2.pvalues["Away_WinPct"]),
    }

    # ----- Model 3: Endogeneity fix -> lagged (pre-determined) price -----
    pdf3 = df.dropna(subset=["Prev_Season_Price", "Away_WinPct"]).copy()
    pdf3 = pdf3.set_index(["Home_Team", "Season"])
    m3 = PanelOLS.from_formula(
        "Home_Margin ~ Prev_Season_Price + Away_WinPct + EntityEffects + TimeEffects",
        data=pdf3,
    ).fit(cov_type="robust")
    results["model3"] = {
        "name": "Lagged price + Team FE + Year FE (robust SE)",
        "n": int(m3.nobs),
        "r2_within": round(float(m3.rsquared_within), 4),
        "ticket_coef": round(float(m3.params["Prev_Season_Price"]), 5),
        "ticket_se": round(float(m3.std_errors["Prev_Season_Price"]), 5),
        "ticket_p": float(m3.pvalues["Prev_Season_Price"]),
        "oppq_coef": round(float(m3.params["Away_WinPct"]), 4),
        "oppq_p": float(m3.pvalues["Away_WinPct"]),
    }

    with open(os.path.join(OUT, "model_results.json"), "w") as f:
        json.dump(results, f, indent=2)

    # ----- Human-readable table -----
    lines = []
    lines.append("=" * 72)
    lines.append("NBA HOME-COURT ADVANTAGE vs. TICKET PRICING — REGRESSION TABLE")
    lines.append("Dependent variable: Home_Margin (Home_Score - Away_Score)")
    lines.append(f"Real games analyzed: {len(df):,}  |  Seasons: "
                 f"{df.Season.min()}-{df.Season.max()}  |  Teams: "
                 f"{df.Home_Team.nunique()}")
    lines.append("=" * 72)
    lines.append("")
    lines.append(f"{'':28}{'M1 OLS':>14}{'M2 FE':>14}{'M3 LagFE':>14}")
    lines.append("-" * 72)

    def row(label, key):
        return (f"{label:28}"
                f"{results['model1'][key]:>14.5f}"
                f"{results['model2'][key]:>14.5f}"
                f"{results['model3'][key]:>14.5f}")

    lines.append(row("Price coef (pts/$)", "ticket_coef"))
    lines.append(row("  robust SE", "ticket_se"))
    lines.append(f"{'  p-value':28}"
                 f"{results['model1']['ticket_p']:>14.3g}"
                 f"{results['model2']['ticket_p']:>14.3g}"
                 f"{results['model3']['ticket_p']:>14.3g}")
    lines.append(row("Opp. quality (Away_WinPct)", "oppq_coef"))
    lines.append("-" * 72)
    lines.append(f"{'N (games)':28}"
                 f"{results['model1']['n']:>14,}"
                 f"{results['model2']['n']:>14,}"
                 f"{results['model3']['n']:>14,}")
    lines.append(f"{'R-squared (within for FE)':28}"
                 f"{results['model1']['r2']:>14.4f}"
                 f"{results['model2']['r2_within']:>14.4f}"
                 f"{results['model3']['r2_within']:>14.4f}")
    lines.append(f"{'Team FE':28}{'no':>14}{'YES':>14}{'YES':>14}")
    lines.append(f"{'Year FE':28}{'no':>14}{'YES':>14}{'YES':>14}")
    lines.append(f"{'Robust SE':28}{'YES':>14}{'YES':>14}{'YES':>14}")
    lines.append("=" * 72)
    lines.append("* p<0.10  ** p<0.05  *** p<0.01")
    table = "\n".join(lines)

    with open(os.path.join(OUT, "regression_table.txt"), "w") as f:
        f.write(table + "\n")

    print(table)
    print(f"\nLeague corr(price, home margin) = "
          f"{results['league']['corr_price_vs_margin']}")
    print(f"HCA slope = {results['league']['hca_slope_per_season']} pts/season")
    return results


if __name__ == "__main__":
    main()
