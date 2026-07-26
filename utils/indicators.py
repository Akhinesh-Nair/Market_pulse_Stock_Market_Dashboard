"""
indicators.py
-------------
Technical indicator calculations using the `ta` library and pandas.
Includes:
- Simple Moving Average (SMA)
- Exponential Moving Average (EMA)
- Relative Strength Index (RSI)
- MACD
"""

import pandas as pd
import ta


def add_moving_averages(df: pd.DataFrame, short_window: int = 20, long_window: int = 50) -> pd.DataFrame:
    """
    Add short-term and long-term Simple Moving Averages to the dataframe.
    """
    df = df.copy()
    df[f"SMA_{short_window}"] = df["Close"].rolling(window=short_window).mean()
    df[f"SMA_{long_window}"] = df["Close"].rolling(window=long_window).mean()
    return df


def add_ema(df: pd.DataFrame, span: int = 20) -> pd.DataFrame:
    """Add an Exponential Moving Average column."""
    df = df.copy()
    df[f"EMA_{span}"] = df["Close"].ewm(span=span, adjust=False).mean()
    return df


def add_rsi(df: pd.DataFrame, window: int = 14) -> pd.DataFrame:
    """Add Relative Strength Index (RSI) using the ta library."""
    df = df.copy()
    df["RSI"] = ta.momentum.RSIIndicator(close=df["Close"], window=window).rsi()
    return df


def add_macd(df: pd.DataFrame) -> pd.DataFrame:
    """Add MACD, MACD signal, and MACD histogram columns."""
    df = df.copy()
    macd = ta.trend.MACD(close=df["Close"])
    df["MACD"] = macd.macd()
    df["MACD_Signal"] = macd.macd_signal()
    df["MACD_Hist"] = macd.macd_diff()
    return df


def add_all_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Convenience function: adds SMA, EMA, RSI, and MACD in one call."""
    df = add_moving_averages(df)
    df = add_ema(df)
    df = add_rsi(df)
    df = add_macd(df)
    return df