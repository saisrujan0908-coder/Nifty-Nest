import pandas as pd
import streamlit as st
import yfinance as yf
import altair as alt
st.set_page_config(page_title="Nifty Nest", page_icon="📈")
st.title("📈 Nifty Nest")
st.caption("Stock market made simple for beginners")

try:
    nifty = yf.Ticker("^NSEI").history(period="5d")["Close"].dropna()
    diff = nifty.iloc[-1] - nifty.iloc[-2]
    st.metric("Nifty 50", f"{nifty.iloc[-1]:,.2f}",
              f"{diff:+.2f} ({diff / nifty.iloc[-2] * 100:+.2f}%)")
except Exception:
    st.warning("Nifty data is not available right now.")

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
st.sidebar.header("About the developer")
st.sidebar.write("**Name:** Sai Srujan")
st.sidebar.write("**Course:** B.Tech CSE, 1st year")
st.sidebar.divider()
st.sidebar.caption("For learning only, not investment advice. "
                   "Data from Yahoo Finance may be delayed or incorrect.")