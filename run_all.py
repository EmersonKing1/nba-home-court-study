"""
run_all.py — reproduce the entire study end to end.

    python run_all.py            # full run (re-fetches game data, ~30s)
    python run_all.py --no-fetch # reuse data/raw/games.csv, just re-analyze
"""
import sys
import runpy
import os

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))


def step(label, module):
    print(f"\n{'='*60}\n>> {label}\n{'='*60}")
    runpy.run_module(module, run_name="__main__")


def main():
    no_fetch = "--no-fetch" in sys.argv
    if not no_fetch:
        step("1/4  Fetch real NBA game data", "fetch_games")
    else:
        print(">> skipping fetch (using existing data/raw/games.csv)")
    step("2/4  Clean & engineer features", "clean_features")
    step("3/4  Run econometric models", "analysis")
    step("4/4  Render killer visual", "make_visuals")
    print("\nDone. See outputs/ for the table, JSON, and chart; "
          "open site/index.html to present.")


if __name__ == "__main__":
    main()
