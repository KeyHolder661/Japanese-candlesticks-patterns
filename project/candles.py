from pathlib import Path

import mplfinance as mpf
import talib
from twelvedata import TDClient

OUTPUT_DIR = Path(__file__).parent / "outputs"

def download_data(ticker, mykey):
    td = TDClient(apikey=mykey)

    data = td.time_series(
        symbol=ticker,
        interval="1day",
        outputsize=20).as_pandas()
    data = data.dropna()
    return data


def detect_candlestick_patterns(df):
    if len(df) < 5:
        print('Not enough data to detect candlestick patterns')
        return df

    open_prices = df['open'].values
    high_prices = df['high'].values
    low_prices = df['low'].values
    close_prices = df['close'].values  # Use 'Adj Close' instead of 'Close'

    if not (len(open_prices) == len(high_prices) == len(low_prices) == len(close_prices)):
        print("Input arrays have different lengths.")
        return df

    patterns = {
        'Engulfing': talib.CDLENGULFING(open_prices, high_prices, low_prices, close_prices),
        'Morning Star': talib.CDLMORNINGSTAR(open_prices, high_prices, low_prices, close_prices, penetration=0.3),
        'Hammer': talib.CDLHAMMER(open_prices, high_prices, low_prices, close_prices),
        'Inverted Hammer': talib.CDLINVERTEDHAMMER(open_prices, high_prices, low_prices, close_prices),
        'Piercing Pattern': talib.CDLPIERCING(open_prices, high_prices, low_prices, close_prices),
        'Three White Soldiers': talib.CDL3WHITESOLDIERS(open_prices, high_prices, low_prices, close_prices),
        'Rising Three Methods': talib.CDLRISEFALL3METHODS(open_prices, high_prices, low_prices, close_prices),
    }

    for pattern_name, pattern in patterns.items():
        df[pattern_name] = pattern
    return df


def filter_patterns(df):
    detected_patterns = df[(df['Engulfing'] != 0) |
                           (df['Morning Star'] != 0) |
                           (df['Hammer'] != 0) |
                           (df['Inverted Hammer'] != 0) |
                           (df['Piercing Pattern'] != 0) |
                           (df['Three White Soldiers'] != 0) |
                           (df['Rising Three Methods'] != 0)]
    return detected_patterns


def plot_candlestick_chart(df, ticker, output_dir=OUTPUT_DIR):
    df = df.copy()
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    # Calculate pivot point, support, and resistance levels
    df['Pivot Point'] = (df['high'].shift(1) + df['low'].shift(1) + df['close'].shift(1)) / 3
    df['Support 1'] = (2 * df['Pivot Point']) - df['high'].shift(1)
    df['Resistance 1'] = (2 * df['Pivot Point']) - df['low'].shift(1)
    # Calculate 8-day EMA
    df['8-Day EMA'] = df['close'].ewm(span=8, adjust=False).mean()
    # Add pivot points, support/resistance, and 8-EMA
    ap_lines = [
        mpf.make_addplot(df['Pivot Point'], color='black', linestyle='--', width=1.5, label='Pivot Point'),
        mpf.make_addplot(df['Support 1'], color='red', linestyle='--', width=2.5, alpha=0.6, label='Support 1'),
        mpf.make_addplot(df['Resistance 1'], color='green', linestyle='--', width=2.5, alpha=0.6, label='Resistance 1'),
        mpf.make_addplot(df['8-Day EMA'], color='blue', linestyle='-', width=2, label='8-Day EMA')
    ]

    # Plot the candlestick chart
    mpf.plot(
        df,
        type='candle',
        style='charles',
        addplot=ap_lines,
        title=f'{ticker} Candlestick Chart',
        ylabel='Price',
        volume=True,
        figsize=(16, 9),
        savefig = {"fname": output_dir / f"{ticker}.png", "dpi": 150, "bbox_inches": "tight"},
    )
