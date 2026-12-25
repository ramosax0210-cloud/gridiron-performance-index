# Gridiron Performance Index (GPI)

An NFL prediction and paper-bankroll dashboard built on EPA (expected points added).

- **`site/`** is the dashboard: `index.html` plus its data files and team logos. Open `site/index.html` in a browser, or host the folder with GitHub Pages.
- **`build/`** is the Python pipeline that rebuilds the data files from free [nflverse](https://github.com/nflverse/nflverse-data) play-by-play, schedules, betting lines and injury reports.

## What's in it

| Tab | What it shows |
|---|---|
| Week Board | Every game, the board's pick and win probability, sportsbook / Kalshi / Polymarket prices, your pick, and why a frozen pick missed |
| Bet Center | Model vs. market: no-vig odds, expected value, stake rules. Usually says NO BET, honestly |
| Performance | Walk-forward backtest 2023–2026 against closing lines, calibration, miss review, version history |
| Bankroll | Two paper bankrolls from Week 2 (every game; 60%+ picks only), paid at real closing moneylines |
| Your Picks | Your own calls against the model |

**Honest bottom line:** in walk-forward testing the model has not beaten the closing betting market. It is a ratings and matchup tool, not a proven betting edge.

## Features that need claude.ai

The GPI chat (talk to the model, voice in and out) and saving your picks from the board only work when the page is opened as a Claude artifact. Hosted anywhere else, the dashboard still works and those parts hide themselves.

## Rebuilding the data

Python 3.11+ with `pandas pyarrow scipy numpy`. Run everything from `build/`.

```bash
cd build
./fetch_data.sh             # nflverse play-by-play, schedules, injuries
python upd_sched.py         # results and kickoff times  -> site/schedule.js
python agg.py               # team-game EPA aggregates
python upd_ovr.py           # 2026 EPA columns            -> site/sumer.js
python upd_inj.py           # injury statuses             -> site/data.js
python qb_news.py           # hand-entered starter changes (edit NEWS first)
python qb_overrides.py
python engine.py 10 25 150  # walk-forward features
python run_eval.py feat_10_25_150.parquet
python export.py            # backtest + upcoming games
python logged.py            # frozen board vs. market
python miss_review.py       # why each frozen pick missed
python build_enginejs.py    # writes site/engine.js
```

Kalshi and Polymarket prices (`build/pm_data.json`) come from a paid data API and are stored as a snapshot.

## Data sources

nflverse (play-by-play, schedules, consensus lines, injury reports), SumerSports (formation and personnel tendencies), ESPN (rosters, depth charts, player stats), open-meteo (weather). Team logos are NFL trademarks, included for personal use only.
