# Tyre-Degradation-model-beta-
# F1 Tyre Degradation Model

A Python project that estimates how much lap time Formula 1 tyres lose as they age, using real 2024 race data from [FastF1](https://docs.fastf1.dev/). It loads race laps, caches them locally, cleans out unrepresentative laps, corrects for fuel burn, and fits a degradation rate for each race and tyre compound.

> **Status:** practice version, working end to end. A larger version with a prediction tool is planned (see [Roadmap](#roadmap)).

## What it does

- Downloads race lap data for 8 races of the 2024 season through FastF1
- Uses a **two-layer cache** so data is only downloaded and processed once
- Cleans the laps down to representative, green-flag racing laps on dry tyres
- Applies a **fuel correction** so lap times are comparable across a race
- Fits a straight line of lap time against tyre age for every race and compound
- Plots the degradation rates as a bar chart in the real tyre colours (red = soft, yellow = medium, white = hard)

## Races covered

Bahrain, Saudi Arabia, Australia, Japan, China, Miami, Monaco, Spain (2024 season, race sessions).

## How it works

### 1. Two-layer cache

| Layer | Folder | Purpose |
|---|---|---|
| FastF1 cache | `f1_cache/` | Raw API data, managed by FastF1. Do not edit. |
| Processed cache | `processed_cache/` | One cleaned `.parquet` file per race, named `year_race_session.parquet` (for example `2024_Bahrain_R.parquet`). |

The first run downloads and processes every race, which takes several minutes. Later runs load straight from the processed cache and finish in seconds. If you change the loading or cleaning logic inside the loader, delete the files in `processed_cache/` so they are rebuilt. Do not delete `f1_cache/` unless you want to re-download everything.

### 2. Cleaning

Starting from FastF1's quick laps, the script keeps only laps where:

- the track status is clear (no yellow flag, safety car or virtual safety car)
- lap time and tyre life are present
- the compound is SOFT, MEDIUM or HARD (wet-weather tyres are removed)
- the lap is not lap 1

### 3. Fuel correction

Cars get faster as fuel burns off, which hides tyre wear. Each lap is corrected back to the same fuel load:

```
FuelCorrectedTime = LapTimeSec + LapNumber * FUEL_EFFECT
```

`FUEL_EFFECT` is currently set to **0.055 s per lap**. This is an **assumption**, not a measured value, and the results depend on it.

### 4. Degradation fit

For each race and compound with at least 30 laps, a straight line (degree 1) is fitted:

```
FuelCorrectedTime = slope * TyreLife + intercept
```

The **slope** is the degradation rate in seconds lost per lap of tyre age. Groups with fewer than 30 laps are skipped.

### 5. Chart

A grouped bar chart shows the slope for each compound at each race, on a dark background with soft, medium and hard in red, yellow and white.

## Installation

Requires Python 3.10 or newer (developed on Python 3.13).

```bash
pip install fastf1 pandas numpy matplotlib pyarrow
```

## Usage

```bash
python main.py
```

Run it from the project folder. The first run is slow while the races download. A chart window opens at the end, and the results table is printed in the terminal.

## Project structure

```
.
├── main.py               # loader, cleaning, fuel correction, fitting and chart
├── f1_cache/             # FastF1 raw cache (auto-created, not committed)
├── processed_cache/      # cleaned race files (auto-created, not committed)
└── README.md
```

Add `f1_cache/` and `processed_cache/` to `.gitignore`. They are large, and anyone can rebuild them by running the script.

## Known limitations

- **All drivers are pooled together.** A fast driver on old tyres can look better than a slow driver on new ones, so pace differences are mixed into the slope. This is the likely cause of the negative slopes seen for some groups, such as Saudi Arabia (soft) and China (soft).
- **The fuel effect is a fixed assumption** (0.055 s per lap) and has not yet been tested for sensitivity.
- **Track evolution is not modelled.** Tracks get faster as rubber is laid down, which can cancel out wear.
- **Data is thin at high tyre ages.** Few stints run past about 15 laps, so the fit is less reliable there.
- **Stint length is not filtered.** Very short stints add noise.
- Results are estimates from one season and should not be treated as exact.

## Roadmap

- [ ] Drop stints shorter than about 8 laps
- [ ] Check for deleted laps and remaining traffic laps
- [ ] Sensitivity check with several fuel-effect values
- [ ] Fit each driver's stint with its own intercept, then average the slopes
- [ ] Prediction tool: enter race, compound and tyre age to get the expected degradation
- [ ] Train/test split and a regression model for prediction
- [ ] Pool all races into one model with a per-track effect

## Tech stack

Python, FastF1, pandas, NumPy, Matplotlib, PyArrow (Parquet)

## Acknowledgements

Timing data from [FastF1](https://github.com/theOehrly/Fast-F1), which accesses official Formula 1 timing data. This project is unofficial and is not associated with Formula 1 or the FIA.

## Author

Your name here
