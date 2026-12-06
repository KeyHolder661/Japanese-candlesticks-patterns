import os
from dotenv import load_dotenv
from candles import download_data, detect_candlestick_patterns, plot_candlestick_chart, filter_patterns


def main():
    from pathlib import Path

    PROJECT_DIR = Path(__file__).parent  # the folder main.py is in
    OUTPUT_DIR = PROJECT_DIR / "outputs"  # project/outputs
    OUTPUT_DIR.mkdir(exist_ok=True)  # create it if it doesn't exist

    load_dotenv()
    API_KEY_TWELVEDATA = os.getenv("API_KEY_TWELVEDATA")

    tickers = ['SPY', 'QQQ', 'OXY', 'ARM', 'CMG']
    start_date = '2024-09-01'
    end_date = '2024-10-20'
    with open(OUTPUT_DIR / 'results.csv', 'w') as f:
        for ticker in tickers:
            df = download_data(ticker, API_KEY_TWELVEDATA)
            plot_candlestick_chart(df, ticker)
            df_with_patterns = detect_candlestick_patterns(df)
            detected_patterns = filter_patterns(df_with_patterns)
            detected_patterns.index = detected_patterns.index.strftime('%Y-%m-%d')

            print(f"\nDetected candlestick patterns for {ticker}:\n\n")
            f.write(f"\nDetected candlestick patterns for {ticker}:\n\n")
            pattern_columns = ['Engulfing',
                               'Morning Star',
                               'Hammer',
                               'Inverted Hammer',
                               'Piercing Pattern',
                               'Three White Soldiers',
                               'Rising Three Methods']  # Adjusted to the relevant pattern columns

            for idx, row in detected_patterns.iterrows():
                non_zero_patterns = row[pattern_columns][row[pattern_columns] != 0]
                if not non_zero_patterns.empty:
                    print(f"Date: {idx}, Patterns: {non_zero_patterns.to_dict()}\n\n")
                    f.write(f"Date: {idx}, Patterns: {non_zero_patterns.to_dict()}\n\n")


if __name__ == "__main__":
    main()
