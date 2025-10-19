import os
import pandas as pd
import yfinance as yf
from datetime import datetime
import streamlit as st

# === PATHS ===
BASE_PATH = r"C:\StockPortfolioDashboard"
DATA_PATH = os.path.join(BASE_PATH, "data")
PORTFOLIO_FILE = os.path.join(DATA_PATH, "portfolio.csv")
WATCHLIST_FILE = os.path.join(DATA_PATH, "watchlist.csv")

# === PAGE CONFIG ===
st.set_page_config(page_title="Stock Portfolio Dashboard", layout="wide")
st.title("📊 Portfolio Dashboard")

# === HELPER FUNCTIONS ===
def format_market_cap(value):
    if pd.isna(value) or value == 0:
        return "N/A"
    value = float(value)
    return f"{value/1e7:.0f}"  # Convert to Cr

def fetch_stock_details(ticker):
    """Fetch stock info from Yahoo Finance"""
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        current = info.get("currentPrice", 0)
        prev_close = info.get("previousClose", 0) or 1
        data = {
            "Ticker": ticker.upper(),
            "Company Name": info.get("longName", "N/A"),
            "Sector": info.get("sector", "N/A"),
            "Current Price": round(current, 2),
            "Change (₹)": round(current - prev_close, 2),
            "Change (%)": f"{round((current - prev_close)/prev_close*100,2)}%",
            "Market Cap (₹ Cr)": format_market_cap(info.get("marketCap",0)),
            "52 Week High": round(info.get('fiftyTwoWeekHigh',0),2),
            "52 Week Low": round(info.get('fiftyTwoWeekLow',0),2),
            "PE Ratio": round(info.get("trailingPE",0),2) if info.get("trailingPE") else "N/A",
            "Dividend Yield (%)": round(info.get("dividendYield",0)*100,2) if info.get("dividendYield") else "N/A",
            "Last Updated": datetime.now().strftime("%Y-%m-%d %H:%M")
        }
        return data
    except Exception as e:
        st.error(f"⚠️ Error fetching data for {ticker}: {e}")
        return None

def save_csv(df, path):
    os.makedirs(DATA_PATH, exist_ok=True)
    df.to_csv(path, index=False)

# === LOAD DATA ===
if os.path.exists(PORTFOLIO_FILE):
    portfolio_df = pd.read_csv(PORTFOLIO_FILE)
else:
    portfolio_df = pd.DataFrame(columns=["Ticker","Company Name","Sector","Quantity","Buy Price",
                                         "Investment","Current Price","Total Value","Profit/Loss (₹)","Change (%)",
                                         "Market Cap (₹ Cr)","52 Week High","52 Week Low","PE Ratio","Dividend Yield (%)","Last Updated"])

if os.path.exists(WATCHLIST_FILE):
    watchlist_df = pd.read_csv(WATCHLIST_FILE)
else:
    watchlist_df = pd.DataFrame(columns=["Ticker","Company Name","Sector","Current Price","Change (₹)","Change (%)",
                                         "Market Cap (₹ Cr)","52 Week High","52 Week Low","PE Ratio","Dividend Yield (%)","Last Updated"])

# === TABS ===
tab1, tab2, tab3 = st.tabs(["💼 Portfolio","✏️ Edit Portfolio","👀 Watchlist"])

import plotly.express as px

# ==================== PORTFOLIO TAB ====================
with tab1:
    st.header("💼 My Portfolio")
    if portfolio_df.empty:
        st.info("Portfolio is empty. Add stocks in the Edit tab.")
    else:
        st.dataframe(portfolio_df, use_container_width=True)

        if st.button("🔄 Refresh All Prices"):
            for i, row in portfolio_df.iterrows():
                details = fetch_stock_details(row["Ticker"])
                if details:
                    portfolio_df.at[i,"Current Price"] = details["Current Price"]
                    portfolio_df.at[i,"Market Cap (₹ Cr)"] = details["Market Cap (₹ Cr)"]
                    portfolio_df.at[i,"52 Week High"] = details["52 Week High"]
                    portfolio_df.at[i,"52 Week Low"] = details["52 Week Low"]
                    portfolio_df.at[i,"PE Ratio"] = details["PE Ratio"]
                    portfolio_df.at[i,"Dividend Yield (%)"] = details["Dividend Yield (%)"]
                    portfolio_df.at[i,"Last Updated"] = details["Last Updated"]
                    # Recalculate totals
                    qty = row.get("Quantity",0)
                    buy = row.get("Buy Price",0)
                    portfolio_df.at[i,"Investment"] = round(qty*buy,2)
                    portfolio_df.at[i,"Total Value"] = round(qty*details["Current Price"],2)
                    portfolio_df.at[i,"Profit/Loss (₹)"] = round(portfolio_df.at[i,"Total Value"]-portfolio_df.at[i,"Investment"],2)
                    portfolio_df.at[i,"Change (%)"] = f"{round((portfolio_df.at[i,'Profit/Loss (₹)']/portfolio_df.at[i,'Investment'])*100,2)}%"
            save_csv(portfolio_df, PORTFOLIO_FILE)
            st.success("✅ All portfolio prices updated!")

        # ----- Graph 1: Portfolio Allocation -----
        st.subheader("📊 Portfolio Allocation (Investment)")
        fig_alloc = px.pie(portfolio_df, names="Ticker", values="Investment", title="Investment Allocation")
        st.plotly_chart(fig_alloc, use_container_width=True)

        # ----- Graph 2: Profit/Loss -----
        st.subheader("📈 Profit/Loss per Stock")
        fig_profit = px.bar(portfolio_df, x="Ticker", y="Profit/Loss (₹)", color="Profit/Loss (₹)",
                            color_continuous_scale=["red","green"], title="Profit / Loss by Stock")
        st.plotly_chart(fig_profit, use_container_width=True)

        # ----- Graph 3: Price History (Optional) -----
        st.subheader("📈 Stock Price History")
        stock_hist_ticker = st.selectbox("Select stock to view price history:", portfolio_df["Ticker"])
        if stock_hist_ticker:
            hist = yf.Ticker(stock_hist_ticker).history(period="6mo")  # Last 6 months
            if not hist.empty:
                fig_line = px.line(hist, x=hist.index, y="Close", title=f"{stock_hist_ticker} Price History")
                st.plotly_chart(fig_line, use_container_width=True)
with tab2:
    st.header("✏️ Add / Edit Portfolio")
    st.subheader("➕ Add New Stock")
    new_ticker = st.text_input("Enter Stock Ticker (e.g., TCS.NS)")
    quantity = st.number_input("Quantity", min_value=0.0, step=1.0)
    buy_price = st.number_input("Buy Price (₹)", min_value=0.0, step=0.01)
    if st.button("Fetch & Add"):
        if new_ticker:
            details = fetch_stock_details(new_ticker)
            if details:
                details["Quantity"] = quantity
                details["Buy Price"] = buy_price
                details["Investment"] = round(quantity*buy_price,2)
                details["Total Value"] = round(quantity*details["Current Price"],2)
                details["Profit/Loss (₹)"] = round(details["Total Value"]-details["Investment"],2)
                details["Change (%)"] = f"{round((details['Profit/Loss (₹)']/details['Investment'])*100,2)}%"
                portfolio_df = pd.concat([portfolio_df,pd.DataFrame([details])], ignore_index=True)
                save_csv(portfolio_df, PORTFOLIO_FILE)
                st.success(f"✅ {new_ticker} added to portfolio!")

    st.subheader("🔁 Edit / Delete Stock")
    if not portfolio_df.empty:
        selected = st.selectbox("Select stock to edit/delete:", [""]+portfolio_df["Ticker"].tolist())
        if selected:
            row = portfolio_df[portfolio_df["Ticker"]==selected].iloc[0]
            new_qty = st.number_input("Quantity", value=row["Quantity"])
            new_buy = st.number_input("Buy Price (₹)", value=row["Buy Price"])
            if st.button("💾 Save Changes"):
                portfolio_df.loc[portfolio_df["Ticker"]==selected,"Quantity"] = new_qty
                portfolio_df.loc[portfolio_df["Ticker"]==selected,"Buy Price"] = new_buy
                # Update calculations
                portfolio_df.loc[portfolio_df["Ticker"]==selected,"Investment"] = round(new_qty*new_buy,2)
                portfolio_df.loc[portfolio_df["Ticker"]==selected,"Total Value"] = round(new_qty*row["Current Price"],2)
                portfolio_df.loc[portfolio_df["Ticker"]==selected,"Profit/Loss (₹)"] = round(portfolio_df.loc[portfolio_df["Ticker"]==selected,"Total Value"].values[0]-portfolio_df.loc[portfolio_df["Ticker"]==selected,"Investment"].values[0],2)
                portfolio_df.loc[portfolio_df["Ticker"]==selected,"Change (%)"] = f"{round((portfolio_df.loc[portfolio_df['Ticker']==selected,'Profit/Loss (₹)'].values[0]/portfolio_df.loc[portfolio_df['Ticker']==selected,'Investment'].values[0])*100,2)}%"
                save_csv(portfolio_df, PORTFOLIO_FILE)
                st.success("✅ Changes saved!")
            if st.button("🗑️ Delete Stock"):
                portfolio_df = portfolio_df[portfolio_df["Ticker"]!=selected]
                save_csv(portfolio_df, PORTFOLIO_FILE)
                st.warning(f"{selected} removed from portfolio!")

# ==================== WATCHLIST TAB ====================
with tab3:
    st.header("👀 Watchlist")

    st.subheader("➕ Add Stock to Watchlist")

    # --- Optional: Predefined popular tickers for easy selection ---
    popular_tickers = ["TCS.NS", "HDFCBANK.NS", "INFY.NS", "RELIANCE.NS", "ICICIBANK.NS"]

    # User can select from popular tickers (scrollable) OR type manually
    selected_tickers = st.multiselect(
        "Select ticker(s) from popular list (or type below):",
        options=popular_tickers
    )

    watch_ticker = st.text_input("Or type a ticker manually", key="watch")

    # Combine manual input and selected tickers
    tickers_to_add = selected_tickers.copy()
    if watch_ticker:
        tickers_to_add.append(watch_ticker.upper())

    if st.button("Fetch & Add to Watchlist"):
        if tickers_to_add:
            for ticker in tickers_to_add:
                # Avoid duplicates
                if ticker not in watchlist_df["Ticker"].tolist():
                    details = fetch_stock_details(ticker)
                    if details:
                        watchlist_df = pd.concat([watchlist_df, pd.DataFrame([details])], ignore_index=True)
                        st.success(f"✅ {ticker} added to watchlist!")
                    else:
                        st.warning(f"⚠️ Could not fetch data for {ticker}")
                else:
                    st.info(f"ℹ️ {ticker} already in watchlist")
            # Save updated CSV
            save_csv(watchlist_df, WATCHLIST_FILE)
        else:
            st.warning("⚠️ No tickers provided to add!")

    # Display current watchlist
    if not watchlist_df.empty:
        st.subheader("📋 Current Watchlist")
        st.dataframe(watchlist_df, use_container_width=True)