"""
app.py
------
Main entry point for the Stock Market Dashboard (Streamlit app).

Features:
- Search any stock by ticker (e.g., AAPL, TSLA, RELIANCE.NS)
- View latest price and daily gain/loss
- Display historical price charts (candlestick / line)
- View company information
- Analyze moving averages, RSI, MACD
- Compare multiple stocks
"""

import os
import streamlit as st
import plotly.graph_objects as go
import pandas as pd

from utils.stock_data import (
    get_company_info,
    get_historical_data,
    get_latest_price,
    get_multiple_stocks_data,
)
from utils.indicators import add_all_indicators


# ---------------------------------------------------------
# Page Config
# ---------------------------------------------------------
st.set_page_config(
    page_title="Market Pulse",
    page_icon="📈",
    layout="wide",
) 

LOGO_PATH = os.path.join("assets", "logo.jpeg")  # Path to the logo image (optional)    

# Sidebar logo (shown if the file exists, skipped silently otherwise
# so the app never crashes if logo.png hasn't been added yet).
if os.path.exists(LOGO_PATH):
    st.sidebar.image(LOGO_PATH, use_container_width=True)

# Header row: logo next to title
col_logo, col_title = st.columns([1, 6])
with col_logo:
    if os.path.exists(LOGO_PATH):
        st.image(LOGO_PATH, width=80)
with col_title:
    st.title(" Market Pulse")
st.caption("Search, analyze, and compare stocks in real time.")


# ---------------------------------------------------------
# Sidebar - Controls
# ---------------------------------------------------------
st.sidebar.header("Settings")

mode = st.sidebar.radio("Mode", ["Single Stock Analysis", "Compare Multiple Stocks"])

period = st.sidebar.selectbox(
    "Time Period",
    ["1mo", "3mo", "6mo", "1y", "2y", "5y", "max"],
    index=2,
)

interval = st.sidebar.selectbox(
    "Interval",
    ["1d", "1wk", "1mo"],
    index=0,
)

chart_type = st.sidebar.selectbox("Chart Type", ["Candlestick", "Line"])

show_sma = st.sidebar.checkbox("Show Moving Averages (SMA 20/50)", value=True)
show_rsi = st.sidebar.checkbox("Show RSI", value=False)
show_macd = st.sidebar.checkbox("Show MACD", value=False)


# ---------------------------------------------------------
# Helper: Build price chart
# ---------------------------------------------------------
def build_price_chart(df: pd.DataFrame, symbol: str, chart_type: str, show_sma: bool) -> go.Figure:
    fig = go.Figure()

    if chart_type == "Candlestick":
        fig.add_trace(
            go.Candlestick(
                x=df["Date"],
                open=df["Open"],
                high=df["High"],
                low=df["Low"],
                close=df["Close"],
                name=symbol,
            )
        )
    else:
        fig.add_trace(go.Scatter(x=df["Date"], y=df["Close"], mode="lines", name=f"{symbol} Close"))

    if show_sma:
        if "SMA_20" in df.columns:
            fig.add_trace(go.Scatter(x=df["Date"], y=df["SMA_20"], mode="lines", name="SMA 20"))
        if "SMA_50" in df.columns:
            fig.add_trace(go.Scatter(x=df["Date"], y=df["SMA_50"], mode="lines", name="SMA 50"))

    fig.update_layout(
        title=f"{symbol} Price Chart",
        xaxis_title="Date",
        yaxis_title="Price",
        xaxis_rangeslider_visible=False,
        height=500,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    return fig


def build_indicator_chart(df: pd.DataFrame, column: str, title: str) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df["Date"], y=df[column], mode="lines", name=column))
    fig.update_layout(title=title, height=250, margin=dict(t=40, b=20))
    return fig


# ---------------------------------------------------------
# SINGLE STOCK MODE
# ---------------------------------------------------------
if mode == "Single Stock Analysis":
    symbol = st.text_input("Enter Stock Ticker", value="AAPL").strip().upper()

    if symbol:
        with st.spinner(f"Fetching data for {symbol}..."):
            info = get_company_info(symbol)
            df = get_historical_data(symbol, period=period, interval=interval)
            latest = get_latest_price(symbol)

        if df.empty:
            st.error("No data found. Please check the ticker symbol (e.g. use RELIANCE.NS for NSE stocks).")
        else:
            df = add_all_indicators(df)

            # --- Top metrics row ---
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Company", info["name"])
            col2.metric(
                "Latest Price",
                f"{latest['price']} {info['currency']}" if latest["price"] else "N/A",
            )
            col3.metric(
                "Daily Change",
                f"{latest['change']}" if latest["change"] is not None else "N/A",
                f"{latest['change_pct']}%" if latest["change_pct"] is not None else None,
            )
            col4.metric("Sector", info["sector"])

            # --- Company info expander ---
            with st.expander("Company Information"):
                st.write(f"**Industry:** {info['industry']}")
                st.write(f"**Exchange:** {info['exchange']}")
                st.write(f"**Market Cap:** {info['market_cap']}")
                st.write(f"**Website:** {info['website']}")
                st.write(info["summary"])

            # --- Price chart ---
            st.plotly_chart(build_price_chart(df, symbol, chart_type, show_sma), use_container_width=True)

            # --- RSI ---
            if show_rsi and "RSI" in df.columns:
                st.plotly_chart(build_indicator_chart(df, "RSI", "Relative Strength Index (RSI)"), use_container_width=True)

            # --- MACD ---
            if show_macd and "MACD" in df.columns:
                fig = go.Figure()
                fig.add_trace(go.Scatter(x=df["Date"], y=df["MACD"], name="MACD"))
                fig.add_trace(go.Scatter(x=df["Date"], y=df["MACD_Signal"], name="Signal"))
                fig.add_trace(go.Bar(x=df["Date"], y=df["MACD_Hist"], name="Histogram"))
                fig.update_layout(title="MACD", height=250, margin=dict(t=40, b=20))
                st.plotly_chart(fig, use_container_width=True)

            # --- Raw data ---
            with st.expander("View Raw Data"):
                st.dataframe(df.tail(50))


# ---------------------------------------------------------
# COMPARE MULTIPLE STOCKS MODE
# ---------------------------------------------------------
else:
    symbols_input = st.text_input(
        "Enter Ticker Symbols (comma-separated)", value="AAPL, TSLA, MSFT"
    )
    symbols = [s.strip().upper() for s in symbols_input.split(",") if s.strip()]

    if symbols:
        with st.spinner("Fetching data..."):
            data = get_multiple_stocks_data(symbols, period=period, interval=interval)

        if not data:
            st.error("No data found for the entered symbols.")
        else:
            # --- Normalized comparison chart (% change from start) ---
            fig = go.Figure()
            for symbol, df in data.items():
                normalized = (df["Close"] / df["Close"].iloc[0] - 1) * 100
                fig.add_trace(go.Scatter(x=df["Date"], y=normalized, mode="lines", name=symbol))

            fig.update_layout(
                title="Relative Performance (% Change)",
                xaxis_title="Date",
                yaxis_title="% Change",
                height=500,
            )
            st.plotly_chart(fig, use_container_width=True)

            # --- Summary table ---
            summary_rows = []
            for symbol in symbols:
                latest = get_latest_price(symbol)
                summary_rows.append(
                    {
                        "Symbol": symbol,
                        "Latest Price": latest["price"],
                        "Change": latest["change"],
                        "Change %": latest["change_pct"],
                    }
                )
            st.subheader("Summary")
            st.dataframe(pd.DataFrame(summary_rows), use_container_width=True)


st.sidebar.markdown("---")
st.sidebar.caption("Built with Streamlit, yfinance, and Plotly.")