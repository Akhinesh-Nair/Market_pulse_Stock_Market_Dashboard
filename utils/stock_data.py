"""
stock_data.py
-------------
Handles all data-fetching logic using yfinance:
- Current/recent price data
- Historical OHLCV data
- Company information (name, sector, market cap, etc.)
- Daily gain/loss calculation
"""

import yfinance as yf
import pandas as pd


def get_ticker_object(symbol: str):
    """Return a yfinance Ticker object for a given symbol."""
    return yf.Ticker(symbol)


def get_company_info(symbol: str) -> dict:
    """
    Fetch basic company information for a stock symbol.
    Returns a dictionary with keys like name, sector, industry,
    market_cap, currency, website, summary.
    """
    ticker = get_ticker_object(symbol)
    try:
        info = ticker.info
    except Exception:
        info = {}

    return {
        "name": info.get("longName", symbol),
        "sector": info.get("sector", "N/A"),
        "industry": info.get("industry", "N/A"),
        "market_cap": info.get("marketCap", "N/A"),
        "currency": info.get("currency", "N/A"),
        "website": info.get("website", "N/A"),
        "summary": info.get("longBusinessSummary", "No description available."),
        "exchange": info.get("exchange", "N/A"),
    }


def get_historical_data(symbol: str, period: str = "6mo", interval: str = "1d") -> pd.DataFrame:
    """
    Fetch historical OHLCV data.

    period: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max
    interval: 1m, 5m, 15m, 30m, 60m, 1d, 1wk, 1mo
    """
    ticker = get_ticker_object(symbol)
    df = ticker.history(period=period, interval=interval)

    if df.empty:
        return df

    df.reset_index(inplace=True)
    return df


def get_latest_price(symbol: str) -> dict:
    """
    Fetch the latest available price and the daily gain/loss
    (compared to the previous close).
    """
    df = get_historical_data(symbol, period="5d", interval="1d")

    if df.empty or len(df) < 2:
        return {"price": None, "change": None, "change_pct": None}

    latest_close = df["Close"].iloc[-1]
    prev_close = df["Close"].iloc[-2]

    change = latest_close - prev_close
    change_pct = (change / prev_close) * 100 if prev_close else 0

    return {
        "price": round(latest_close, 2),
        "change": round(change, 2),
        "change_pct": round(change_pct, 2),
    }


def get_multiple_stocks_data(symbols: list, period: str = "6mo", interval: str = "1d") -> dict:
    """
    Fetch historical data for multiple symbols at once.
    Returns a dict of {symbol: DataFrame}.
    """
    data = {}
    for symbol in symbols:
        df = get_historical_data(symbol, period=period, interval=interval)
        if not df.empty:
            data[symbol] = df
    return data