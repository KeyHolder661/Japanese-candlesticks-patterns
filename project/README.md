# Japanese Candlestick Pattern Finder

Finds classic Japanese candlestick patterns in daily stock data and draws annotated candlestick charts with pivot points, support and resistance levels, and an 8-day EMA.

A small hobby project, meant as supplementary material for anyone learning to spot candlestick patterns.

<img width="1844" height="1258" alt="image" src="https://github.com/user-attachments/assets/dad1ac68-0fb8-4dad-a2e6-75f9e2e873a4" />


## What it does

For each ticker in the list (by default `SPY`, `QQQ`, `OXY`, `ARM` and `CMG`), the script:

1. downloads daily price data from the [Twelve Data](https://twelvedata.com) API;
2. detects seven candlestick patterns with [TA-Lib](https://ta-lib.org):
   - Engulfing
   - Morning Star
   - Hammer
   - Inverted Hammer
   - Piercing Pattern
   - Three White Soldiers
   - Rising Three Methods
3. saves a candlestick chart for each ticker, with:
   - the **pivot point**, **support 1** and **resistance 1**, calculated from the previous day's high, low and close;
   - the **8-day exponential moving average (EMA)**;
4. writes a report listing the dates on which each pattern appeared.

Pattern signals follow TA-Lib's convention: `100` is a bullish signal, `-100` a bearish one.

## Project structure

```
project/
├── candles.py         # functions: download, detect, filter, plot
├── main.py            # runs everything and saves the results
├── notebooks/         # a walkthrough notebook
├── tests/             # small tests on hand-made data
├── outputs/           # generated charts and reports (not committed)
├── Dockerfile
└── requirements.txt
```

## Setup

### 1. Get a free API key

Sign up at [twelvedata.com](https://twelvedata.com/pricing). The free plan is enough for this project.

### 2. Add the key to a `.env` file

Copy the example file, and paste your key into it:

```bash
cp .env.example .env
```

```
API_KEY_TWELVEDATA=your_key_here
```

No quotes, and no spaces around the `=`. The `.env` file is listed in `.gitignore`, so your key is never committed.

## Running it

### Locally, with uv

```bash
uv sync
uv run python project/main.py
```

The charts and the report appear in `project/outputs/`.

> **About TA-Lib:** recent versions of the `ta-lib` Python package come with the C library included, so `uv sync` is usually enough. If the installation fails, install the TA-Lib C library first (on macOS: `brew install ta-lib`), then try again.

### With Docker

From the `project/` folder:

```bash
docker build -t candles .
docker run --rm --env-file .env -v "$(pwd)/outputs:/app/outputs" candles
```

- `--env-file .env` passes your API key into the container, so it never becomes part of the image.
- `-v` shares the `outputs/` folder with the container, so the charts are saved on your computer.

Docker Desktop must be running.

## Tests

A few small tests check the pattern detection, the filtering and the chart saving, using hand-made data, with no API calls and no key needed:

```bash
uv run pytest -v
```

## Disclaimer

This project is for educational purposes only. Candlestick patterns are a popular charting tradition, but they are **not** a proven way to predict prices, and nothing here is financial advice.
