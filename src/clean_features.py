"""
clean_features.py
-----------------
Merge real game data with ticket prices and engineer the variables the
econometric models need. Produces one row per game.

Inputs (data/raw/):
    games.csv                 - real, from fetch_games.py
    ticket_prices_league.csv  - real league-average FCI ticket prices

Output (data/processed/):
    panel.csv

Engineered columns:
    Home_Margin          dependent variable (real)
    Home_WinPct          home team's season win% (computed from real games)
    Away_WinPct          opponent's season win% (real) -> "team quality" control
    League_Avg_Ticket    real league-average ticket price for that season
    Ticket_Price         team-level price (league avg x labeled market tier)
    Prev_Season_Price    lagged team-level price (endogeneity instrument)

NOTE ON TICKET PRICES
---------------------
League-average prices are REAL (published FCI figures). Full team-by-season
historical prices are paywalled (Team Marketing Report / Statista), so the
team-level price is DERIVED: league average for the season multiplied by a
fixed, documented market-tier multiplier per franchise. This is transparent
and reproducible; swap MARKET_TIER for purchased FCI team data to make the
panel fully real. The league-level analysis does not depend on this step.
"""

import os
import pandas as pd

RAW = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
PROC = os.path.join(os.path.dirname(__file__), "..", "data", "processed")

# Documented market-tier multipliers applied to the league average.
# Based on long-run relative market size / demand (large-market & premium
# venues > league average; smaller markets < average). Labeled as an estimate.
MARKET_TIER = {
    "GSW": 1.55, "NYK": 1.50, "LAL": 1.45, "BOS": 1.35, "MIA": 1.25,
    "CHI": 1.20, "BKN": 1.20, "LAC": 1.20, "TOR": 1.15, "PHI": 1.10,
    "HOU": 1.10, "DAL": 1.05, "WAS": 1.05, "DEN": 1.05, "PHX": 1.00,
    "POR": 1.00, "ATL": 0.95, "SAC": 0.95, "ORL": 0.95, "CLE": 0.95,
    "SAS": 0.90, "MIL": 0.90, "DET": 0.90, "MIN": 0.90, "IND": 0.85,
    "UTA": 0.90, "OKC": 0.90, "NOP": 0.85, "MEM": 0.85, "CHA": 0.85,
    # legacy / relocated abbreviations present in older seasons
    "NJN": 1.10, "NOH": 0.85,
}
DEFAULT_TIER = 1.00


def season_winpct(games: pd.DataFrame) -> pd.DataFrame:
    """Each team's win% within each season, from the real results."""
    home = games[["Season", "Home_Team", "Home_Win"]].rename(
        columns={"Home_Team": "Team", "Home_Win": "Win"}
    )
    away = games[["Season", "Away_Team", "Home_Win"]].copy()
    away["Win"] = 1 - away["Home_Win"]
    away = away.rename(columns={"Away_Team": "Team"})[["Season", "Team", "Win"]]

    both = pd.concat([home, away], ignore_index=True)
    wp = both.groupby(["Season", "Team"])["Win"].mean().reset_index()
    return wp.rename(columns={"Win": "WinPct"})


def main():
    os.makedirs(PROC, exist_ok=True)

    games = pd.read_csv(os.path.join(RAW, "games.csv"))
    league = pd.read_csv(
        os.path.join(RAW, "ticket_prices_league.csv"), comment="#"
    )

    # --- team quality (season win%) from real games ---
    wp = season_winpct(games)

    g = games.merge(
        wp.rename(columns={"Team": "Home_Team", "WinPct": "Home_WinPct"}),
        on=["Season", "Home_Team"], how="left",
    )
    g = g.merge(
        wp.rename(columns={"Team": "Away_Team", "WinPct": "Away_WinPct"}),
        on=["Season", "Away_Team"], how="left",
    )

    # --- league-average ticket price (real) ---
    g = g.merge(league, on="Season", how="left")

    # --- team-level ticket price (derived, labeled) ---
    g["Tier"] = g["Home_Team"].map(MARKET_TIER).fillna(DEFAULT_TIER)
    g["Ticket_Price"] = (g["League_Avg_Ticket"] * g["Tier"]).round(2)

    # --- lagged team-level price (endogeneity instrument) ---
    team_price = (
        g[["Season", "Home_Team", "Ticket_Price"]]
        .drop_duplicates()
        .sort_values(["Home_Team", "Season"])
    )
    team_price["Prev_Season_Price"] = team_price.groupby("Home_Team")[
        "Ticket_Price"
    ].shift(1)
    g = g.merge(
        team_price[["Season", "Home_Team", "Prev_Season_Price"]],
        on=["Season", "Home_Team"], how="left",
    )

    cols = [
        "Season", "Date", "GAME_ID", "Home_Team", "Away_Team",
        "Home_Score", "Away_Score", "Home_Margin", "Home_Win",
        "Home_WinPct", "Away_WinPct",
        "League_Avg_Ticket", "Ticket_Price", "Prev_Season_Price",
    ]
    panel = g[cols].sort_values(["Season", "Date"]).reset_index(drop=True)

    out_path = os.path.join(PROC, "panel.csv")
    panel.to_csv(out_path, index=False)
    print(f"Wrote {len(panel)} rows -> {os.path.relpath(out_path)}")
    print(f"Seasons: {panel.Season.min()}-{panel.Season.max()}  "
          f"Teams: {panel.Home_Team.nunique()}")
    print(f"Rows with lagged price: {panel.Prev_Season_Price.notna().sum()}")
    return panel


if __name__ == "__main__":
    main()
