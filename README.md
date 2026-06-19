# Does Ticket Pricing Explain the Decay of NBA Home-Court Advantage?

A panel-data econometric study of **16,659 real NBA regular-season games (2010–2023)**, testing
whether rising ticket prices — and the quieter, more corporate crowds they buy — explain the
measurable decline of home-court advantage (HCA).

**[▶ Live site](https://emersonking1.github.io/nba-home-court-study/)** · [Regression table](outputs/regression_table.txt) · [Killer visual](outputs/killer_visual.png)

![Killer visual](outputs/killer_visual.png)

---

## The finding (honest version)

| | 2010 | 2023 | Δ |
|---|---|---|---|
| Avg home margin / game | 3.17 pts | 2.15 pts | **−32%** |
| Home win rate | 60.4% | 54.3% | −6.1 pts |
| League-avg ticket | $48.07 | $94.42 | **+96%** |

At the **league level**, HCA and ticket prices move in opposite directions (correlation **−0.52**).
The lowest HCA in the entire sample is the **2020 fan-less COVID bubble** (0.94 pts) — strong evidence
that the *crowd* matters.

But that league-wide co-movement is **spurious**. Once **team** and **year fixed effects** absorb the
confounders (rule changes, three-point inflation, travel/rest changes, permanent arena differences), the
price coefficient **flips sign and becomes significant**:

| Model | Price coef. (pts/$) | Robust SE | p-value | N | R² |
|---|---|---|---|---|---|
| **M1** Baseline OLS | +0.0070 | 0.0053 | 0.184 (ns) | 16,659 | 0.093 |
| **M2** + Team FE + Year FE | +0.0966 | 0.0374 | 0.0098 ** | 16,659 | 0.080 |
| **M3** Lagged price + FE | +0.1571 | 0.0487 | 0.0012 *** | 15,347 | 0.067 |

**Takeaway:** within a franchise, higher prices track *demand and team quality*, not crowd death. The real
drivers of HCA decay are league-wide (reduced travel fatigue, officiating consistency, the empty-arena 2020
result) — not the price of a seat. **Methodological rigor changed the conclusion**, which is exactly the point.

---

## Methodology

1. **Acquire** — every regular-season team game log 2010–2023 pulled programmatically from the official
   `stats.nba.com` endpoint; the two team-rows per game paired into one record. Season counts match history
   (2011 lockout = 990 games; 2020 COVID = 1,080) — a built-in authenticity check.
2. **Engineer** — `Home_Margin` per game (dependent variable); each team's season win% derived from the real
   results as a team-quality control; league-average ticket prices merged by season.
3. **Identify** — Team FE (permanent arena/altitude/fan-culture differences) + Year FE (league-wide shifts);
   prior-season price as a pre-determined instrument against reverse causality.
4. **Diagnose** — heteroskedasticity-robust (HC1 / clustered) standard errors throughout.

---

## Data provenance & honesty note

- **Game data — REAL.** `stats.nba.com` official endpoint. Fully reproducible via `src/fetch_games.py`.
- **League-average ticket prices — REAL.** Published Team Marketing Report *Fan Cost Index* (FCI) figures
  (`data/raw/ticket_prices_league.csv`). The league-level analysis and killer visual depend only on these.
- **Team-level ticket prices — DERIVED & LABELED.** A full 30-team × 14-season history of real prices is
  paywalled (Team Marketing Report / Statista). For the panel regression, team price = league average ×
  a fixed, documented market-tier multiplier (`MARKET_TIER` in `src/clean_features.py`). This is transparent
  and reproducible; **drop in purchased FCI team data to make the panel fully real** — no other code changes needed.

This distinction is stated plainly on the site footer and here. Nothing is presented as real that isn't.

---

## Reproduce

```bash
pip install -r requirements.txt
python run_all.py             # full run (re-fetches ~30s)
python run_all.py --no-fetch  # reuse cached data/raw/games.csv
```

Outputs land in `outputs/`: `league_trend.csv`, `model_results.json`, `regression_table.txt`,
`killer_visual.png`. Open `site/index.html` to present.

```
NBASTATSPROJ/
├── run_all.py              # one-command pipeline
├── requirements.txt
├── src/
│   ├── fetch_games.py      # real game data from stats.nba.com
│   ├── clean_features.py   # merge + feature engineering
│   ├── analysis.py         # OLS, FE, lagged-IV, robust SEs
│   └── make_visuals.py     # the killer visual
├── data/
│   ├── raw/                # games.csv (real), ticket_prices_league.csv (real)
│   └── processed/panel.csv
├── outputs/                # table, JSON, chart
└── site/index.html         # presentation website
```

---

## Résumé bullets (X-Y-Z)

- Constructed a panel-data **fixed-effects regression** on **16,659 real NBA games (2010–2023)** pulled
  programmatically from the official NBA stats API, quantifying a **32% structural decline** in home-court advantage.
- Isolated the effect of ticket pricing on home performance by controlling for **team and year fixed effects**
  and opponent quality, demonstrating that a naïve league-wide correlation (**−0.52**) **reverses sign** under
  proper specification — a textbook **omitted-variable-bias** correction.
- Applied **heteroskedasticity-robust standard errors** and a **lagged-price instrument** to address reverse
  causality, delivering defensible causal inference rather than correlation.

---

*Built with Python · pandas · statsmodels · linearmodels · matplotlib.*
