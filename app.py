import pandas as pd
import streamlit as st
import yfinance as yf
import altair as alt
st.set_page_config(page_title="Nifty Nest", page_icon="📈")
st.title("📈 Nifty Nest")
st.caption("Stock market made simple for beginners")
@st.cache_data(ttl=900)
def world_headline():
    stocks = {"Apple": "AAPL", "Microsoft": "MSFT", "Nvidia": "NVDA",
              "Google": "GOOGL", "Amazon": "AMZN", "Meta": "META",
              "Tesla": "TSLA", "TSMC": "TSM"}
    close = yf.download(list(stocks.values()), period="7d",
                        progress=False)["Close"]
    parts = []
    for name, symbol in stocks.items():
        prices = close[symbol].dropna()
        if len(prices) > 1:
            pct = (prices.iloc[-1] / prices.iloc[-2] - 1) * 100
            mark = "🟢 ▲" if pct > 0 else "🔴 ▼" if pct < 0 else "⚪"
            parts.append(f"{mark} {name} {abs(pct):.2f}%")
    if not parts:
        raise ValueError("No data")
    return "  |  ".join(parts), close.index[-1]

st.subheader("🌍 Big global companies")
try:
    headline, day = world_headline()
    st.info(headline)
    st.caption(f"US market share price change, latest date {day:%d %b %Y}")
except Exception:
    st.warning("Global prices are not available right now.")
try:
    nifty = yf.Ticker("^NSEI").history(period="5d")["Close"].dropna()
    diff = nifty.iloc[-1] - nifty.iloc[-2]
    st.metric("Nifty 50", f"{nifty.iloc[-1]:,.2f}",
              f"{diff:+.2f} ({diff / nifty.iloc[-2] * 100:+.2f}%)")
except Exception:
    st.warning("Nifty data is not available right now.")
@st.cache_data(ttl=900)
def nifty_moves():
    symbols = pd.read_csv("ind_nifty50list.csv")["Symbol"]
    close = yf.download([s + ".NS" for s in symbols], period="7d",
                        progress=False)["Close"].dropna(how="all")
    moves = (close.iloc[-1] / close.iloc[-2] - 1) * 100
    moves = moves.dropna().sort_values(ascending=False)
    if moves.empty:
        raise ValueError("No data")
    moves.index = moves.index.str.replace(".NS", "", regex=False)
    return moves, close.index[-1]

st.subheader("Nifty 50: gainers and losers")
try:
    moves, price_date = nifty_moves()
    up = moves[moves > 0]
    down = moves[moves < 0].sort_values()
    st.caption(f"Prices for {price_date:%d %b %Y}. "
               f"{len(up)} up, {len(down)} down, out of {len(moves)} loaded.")
    left, right = st.columns(2)
    with left:
        st.write("**Top gainers**")
        for name, pct in up.head(5).items():
            st.success(f"{name}  ▲ {pct:.2f}%")
    with right:
        st.write("**Top losers**")
        for name, pct in down.head(5).items():
            st.error(f"{name}  ▼ {abs(pct):.2f}%")
except Exception:
    st.warning("Gainers and losers are not available right now.")
companies = pd.read_csv("EQUITY_L.csv")
names = companies["NAME OF COMPANY"] + " (" + companies["SYMBOL"] + ")"
choice = st.selectbox("Choose a company", names)
symbol = companies.loc[names == choice, "SYMBOL"].iloc[0]

try:
    data = yf.Ticker(symbol + ".NS").history(period="max").dropna(subset=["Close"])
except Exception:
    st.error("Could not get data. Try again later.")
    st.stop()

if data.empty:
    st.error("No data found for this company.")
    st.stop()

latest = data["Close"].iloc[-1]
previous = data["Close"].iloc[-2] if len(data) > 1 else latest
change = latest - previous
st.metric("Latest price (₹)", f"{latest:.2f}",
          f"{change:+.2f} ({change / previous * 100:+.2f}%)")
year = data[data.index >= data.index[-1] - pd.DateOffset(weeks=52)]
low, high = year["Low"].min(), year["High"].max()
col1, col2 = st.columns(2)
col1.metric("52-week low (₹)", f"{low:.2f}")
col2.metric("52-week high (₹)", f"{high:.2f}")
days = {"1 month": 21, "1 year": 252, "5 years": 1260, "All": len(data)}
period = st.radio("Time period", list(days), horizontal=True)
chart = alt.Chart(data.tail(days[period]).reset_index()).mark_line().encode(
    x="Date:T",
    y=alt.Y("Close:Q", scale=alt.Scale(zero=False), title="Price (₹)"),
    tooltip=["Date:T", alt.Tooltip("Close:Q", format=".2f")],
)
st.altair_chart(chart, width="stretch")

st.subheader("Daily readings")
st.dataframe(data.tail(10)[["Open", "High", "Low", "Close", "Volume"]])

st.subheader("What if you invested ₹1,000 five years ago?")
if len(data) > 1260:
    value = 1000 * latest / data["Close"].iloc[-1260]
    st.write(f"It would be worth about ₹{value:,.0f} today.")
else:
    st.write("This company does not have five years of data.") 
with st.expander("📘 Stock market words made simple"):
    st.write("**Share:** a small part of ownership in a company.")
    st.write("**Nifty 50:** an index tracking 50 large companies on NSE.")
    st.write("**Volume:** the number of shares traded.")
    st.write("**52-week high/low:** highest and lowest price in a year.")
st.sidebar.header("About the developer")
st.sidebar.write("**Name:** Sai Srujan")
st.sidebar.write("**Course:** B.Tech CSE, 1st year")
st.sidebar.divider()
st.sidebar.caption("For learning only, not investment advice. "
                   "Data from Yahoo Finance may be delayed or incorrect.")