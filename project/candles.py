from twelvedata import TDClient
import pandas as pd
import talib
import matplotlib.pyplot as plt
import mplfinance as mpf
import os
from dotenv import load_dotenv
import logging

logger = logging.getLogger(__name__)
load_dotenv()
API_KEY_TWELVEDATA=os.getenv("API_KEY_TWELVEDATA")

def download_data(ticker):
    api_key = API_KEY_TWELVEDATA
    td = TDClient(apikey=API_KEY_TWELVEDATA)

    data = td.time_series(
        symbol=ticker,
        interval="1day",
        outputsize=20).as_pandas()
    data = data.dropna()
    return data

ticker = 'MSFT'
download_data(ticker)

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


data = download_data(ticker)
patterns = detect_candlestick_patterns(data)
filtered_patterns = filter_patterns(patterns)

def plot_candlestick_chart(df, ticker):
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
        savefig=dict(fname=f"outputs/{ticker}.png", dpi=150, bbox_inches="tight"),
    )


plot_candlestick_chart(data, ticker)

tickers = ['SPY', 'QQQ', 'OXY', 'ARM', 'CMG']
start_date = '2024-09-01'
end_date = '2024-10-20'
with open('../results.csv', 'w') as f:
    for ticker in tickers:
        df = download_data(ticker)
        df_with_patterns = detect_candlestick_patterns(df)
        detected_patterns = filter_patterns(df_with_patterns)
        detected_patterns.index = detected_patterns.index.strftime('%Y-%m-%d')

        print(f"\nDetected candlestick patterns for {ticker}:\n\n")
        f.write(f"\nDetected candlestick patterns for {ticker}:\n\n")
        pattern_columns = detected_patterns.columns[5:]  # Adjusted to the relevant pattern columns


        for idx, row in detected_patterns.iterrows():
            non_zero_patterns = row[pattern_columns][row[pattern_columns] != 0]
            if not non_zero_patterns.empty:
                print(f"Date: {idx}, Patterns: {non_zero_patterns.to_dict()}\n\n")
                f.write(f"Date: {idx}, Patterns: {non_zero_patterns.to_dict()}\n\n")