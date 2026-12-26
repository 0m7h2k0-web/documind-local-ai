import time
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from curl_cffi import requests as curl_requests
from typing import Dict, Any

def analyze_stock(ticker: str, period: str = "6mo") -> Dict[str, Any]:
    session = curl_requests.Session(impersonate="chrome", timeout=30)
    stock = yf.Ticker(ticker.upper().strip(), session=session)

    df = pd.DataFrame()
    last_error = None

    for attempt in range(3):
        try:
            df = stock.history(period=period, timeout=30)
            if not df.empty:
                break
        except Exception as e:
            last_error = e
            time.sleep(1.5)

    if df.empty:
        raise ValueError(
            f"Could not fetch market data for '{ticker}' (Yahoo Finance timed out or ticker is invalid). "
            f"Check your internet connection and try again. Details: {last_error}"
        )

    df["SMA_20"] = df["Close"].rolling(window=20).mean()
    df["EMA_50"] = df["Close"].ewm(span=50, adjust=False).mean()
    df["Daily_Return"] = df["Close"].pct_change() * 100

    latest_close = round(float(df["Close"].iloc[-1]), 2)
    sma_20 = round(float(df["SMA_20"].iloc[-1]), 2) if pd.notna(df["SMA_20"].iloc[-1]) else latest_close
    volatility = round(float(df["Daily_Return"].std()), 2)

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df.index, y=df["Close"], mode="lines", name="Close Price"))
    fig.add_trace(go.Scatter(x=df.index, y=df["SMA_20"], mode="lines", name="20-Day SMA"))
    fig.add_trace(go.Scatter(x=df.index, y=df["EMA_50"], mode="lines", name="50-Day EMA"))
    fig.update_layout(
        title=f"{ticker.upper()} Price & Moving Averages ({period})",
        xaxis_title="Date",
        yaxis_title="Price",
    )

    return {
        "metrics": {
            "latest_close": latest_close,
            "sma_20": sma_20,
            "daily_volatility_pct": volatility,
        },
        "figure": fig,
        "chart_json": fig.to_dict(),
    }
