import pandas as pd
import pytest
from candles import detect_candlestick_patterns, filter_patterns, plot_candlestick_chart

PATTERN_NAMES = [
    "Engulfing",
    "Morning Star",
    "Hammer",
    "Inverted Hammer",
    "Piercing Pattern",
    "Three White Soldiers",
    "Rising Three Methods",
]


@pytest.fixture
def prices():
    """Six valid daily candles, oldest to newest."""
    return pd.DataFrame(
        {
            "open": [10.0, 10.5, 11.0, 10.8, 11.2, 11.5],
            "high": [10.8, 11.2, 11.4, 11.3, 11.9, 12.0],
            "low": [9.8, 10.2, 10.6, 10.4, 11.0, 11.3],
            "close": [10.5, 11.0, 10.8, 11.2, 11.5, 11.8],
            "volume": [1000, 1200, 900, 1100, 1300, 1250],
        },
        index=pd.date_range("2024-09-02", periods=6, freq="D"),
    )


def test_detect_adds_all_pattern_columns(prices):
    result = detect_candlestick_patterns(prices.copy())
    for name in PATTERN_NAMES:
        assert name in result.columns, f"Column '{name}' was not added"


def test_detect_keeps_number_of_rows(prices):
    result = detect_candlestick_patterns(prices.copy())
    assert len(result) == len(prices)


def test_pattern_values_are_signals(prices):
    result = detect_candlestick_patterns(prices.copy())
    for name in PATTERN_NAMES:
        values = set(result[name].unique())
        assert all(-100 <= element <= 100 for element in values), f"Unexpected values in '{name}': {values}"


def test_short_data_is_returned_unchanged(prices):
    short = prices.head(3).copy()
    result = detect_candlestick_patterns(short)
    assert list(result.columns) == list(prices.columns)


def test_filter_keeps_only_rows_with_a_pattern(prices):
    df = prices.copy()
    for name in PATTERN_NAMES:
        df[name] = 0
    df.loc[df.index[1], "Hammer"] = 100
    df.loc[df.index[4], "Engulfing"] = -100

    result = filter_patterns(df)

    assert list(result.index) == [df.index[1], df.index[4]]


def test_plot_saves_png(prices, tmp_path):
    plot_candlestick_chart(prices.copy(), "TEST",output_dir=tmp_path)
    assert (tmp_path / "TEST.png").exists(), "The chart PNG was not created"
