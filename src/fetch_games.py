"""
fetch_games.py
--------------
Pull real NBA regular-season team game logs from the official stats.nba.com
endpoint and assemble one row per GAME (home + away paired).

Source: stats.nba.com  /stats/leaguegamelog  (free, official, no key required)
Output: data/raw/games.csv

Each output row:
    Season, Date, GAME_ID, Home_Team, Away_Team,
    Home_Score, Away_Score, Home_Margin, Home_Win
"""

import time
import json
import urllib.request
import os
import pandas as pd

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Referer": "https://www.nba.com/",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Connection": "keep-alive",
}

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "raw")


def season_str(start_year: int) -> str:
    """2010 -> '2010-11' (NBA season label format the API expects)."""
    return f"{start_year}-{str(start_year + 1)[-2:]}"


def fetch_season(start_year: int) -> pd.DataFrame:
    season = season_str(start_year)
    url = (
        "https://stats.nba.com/stats/leaguegamelog?"
        "Counter=0&Direction=DESC&LeagueID=00&PlayerOrTeam=T"
        f"&Season={season}&SeasonType=Regular+Season&Sorter=DATE"
    )
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.load(resp)

    rs = payload["resultSets"][0]
    df = pd.DataFrame(rs["rowSet"], columns=rs["headers"])

    # Each game appears twice (one row per team). Pair them on GAME_ID.
    # The home team's MATCHUP contains "vs." ; the away team's contains "@".
    df["is_home"] = df["MATCHUP"].str.contains("vs.", regex=False)

    home = df[df["is_home"]].copy()
    away = df[~df["is_home"]].copy()

    merged = home.merge(
        away,
        on="GAME_ID",
        suffixes=("_home", "_away"),
        validate="one_to_one",
    )

    out = pd.DataFrame(
        {
            "Season": start_year,
            "Date": merged["GAME_DATE_home"],
            "GAME_ID": merged["GAME_ID"],
            "Home_Team": merged["TEAM_ABBREVIATION_home"],
            "Away_Team": merged["TEAM_ABBREVIATION_away"],
            "Home_Score": merged["PTS_home"].astype(int),
            "Away_Score": merged["PTS_away"].astype(int),
        }
    )
    out["Home_Margin"] = out["Home_Score"] - out["Away_Score"]
    out["Home_Win"] = (out["Home_Margin"] > 0).astype(int)
    return out


def main(start=2010, end=2023):
    """Fetch seasons [start, end] inclusive (by start year)."""
    os.makedirs(OUT_DIR, exist_ok=True)
    frames = []
    for yr in range(start, end + 1):
        label = season_str(yr)
        for attempt in range(3):
            try:
                frame = fetch_season(yr)
                print(f"  {label}: {len(frame):>4} games")
                frames.append(frame)
                break
            except Exception as e:  # noqa: BLE001 - network retry
                print(f"  {label}: attempt {attempt+1} failed ({e}); retrying")
                time.sleep(3)
        else:
            print(f"  {label}: SKIPPED after 3 attempts")
        time.sleep(1.2)  # be polite to the endpoint

    all_games = pd.concat(frames, ignore_index=True)
    out_path = os.path.join(OUT_DIR, "games.csv")
    all_games.to_csv(out_path, index=False)
    print(f"\nWrote {len(all_games)} games -> {os.path.relpath(out_path)}")
    return all_games


if __name__ == "__main__":
    main()
