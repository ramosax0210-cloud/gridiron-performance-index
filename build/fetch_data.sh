#!/usr/bin/env bash
# Download the free nflverse data the models are built from.
set -e
mkdir -p ../data/raw && cd ../data/raw
base=https://github.com/nflverse/nflverse-data/releases/download
for y in 2021 2022 2023 2024 2025 2026; do curl -sL -o pbp_$y.parquet $base/pbp/play_by_play_$y.parquet; done
curl -sL -o games.csv $base/schedules/games.csv
curl -sL -o inj.parquet $base/injuries/injuries_2026.parquet
echo "done"
