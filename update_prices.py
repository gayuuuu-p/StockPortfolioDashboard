import os
import pandas as pd
import yfinance as yf
from datetime import datetime

# === FILE PATHS ===
BASE_PATH = r"C:\StockPortfolioDashboard"
DATA_PATH = os.path.join(BASE_PATH, "data")
PORTFOLIO_FILE = os.path.join(DATA_PATH, "portfolio.csv")
WATCHLIST_FILE = os.path.join(DATA_PATH, "watchlist.csv")

# === FETCH LATEST STOCK DATA ===
def fetch_stock_data(ticker):
    try:
        stock = yf.Ticker(ticker)
        info = stock.history(period="1d")

        if info.empty:
            return None

        current_price = round(info["Close"].iloc[-1], 2)
        prev_close = round(info["Close"].iloc[-2], 2) if len(info) > 1 else current_price
        change_percent = round(((current_price - prev_close) / prev_close) * 100, 2)

        return {
            "Ticker": ticker,
            "Current Price": current_price,
            "Change (%)": change_percent
        }

    except Exception as e:
        print(f"⚠️ Error fetching {ticker}: {e}")
        return None

# === UPDATE PORTFOLIO ===
def update_portfolio():
    if not os.path.exists(PORTFOLIO_FILE):
        print(f"⚠️ Portfolio file not found: {PORTFOLIO_FILE}")
        return

    df = pd.read_csv(PORTFOLIO_FILE)
    if df.empty or "Ticker" not in df.columns:
        print(f"⚠️ No tickers found in {PORTFOLIO_FILE}")
        return

    print("\n📊 Updating Portfolio...\n")

    for i, row in df.iterrows():
        ticker = str(row["Ticker"]).strip()
        if not ticker:
            continue

        data = fetch_stock_data(ticker)
        if not data:
            continue

        # --- Calculations ---
        try:
            qty = float(row["Quantity"])
            buy_price = float(row["Buy Price"])
            current_price = float(data["Current Price"])

            investment = qty * buy_price
            total_value = qty * current_price
            profit_loss = total_value - investment
            change_percent = (profit_loss / investment) * 100 if investment != 0 else 0

            # Prevent dtype warnings by forcing float
            df.at[i, "Investment (Cost)"] = float(round(investment, 2))
            df.at[i, "Total Value"] = float(round(total_value, 2))
            df.at[i, "Profit/Loss (₹)"] = float(round(profit_loss, 2))
            df.at[i, "Change (%)"] = float(round(change_percent, 2))
            df.at[i, "Current Price"] = float(current_price)
        except Exception as e:
            print(f"⚠️ Calculation error for {ticker}: {e}")
            continue

        df.at[i, "Last Updated"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"✅ Updated {ticker}: ₹{current_price} | {round(change_percent, 2)}%")

    df.to_csv(PORTFOLIO_FILE, index=False)
    print("\n💾 Portfolio updated successfully!\n")

# === UPDATE WATCHLIST ===
def update_watchlist():
    if not os.path.exists(WATCHLIST_FILE):
        print(f"⚠️ Watchlist file not found: {WATCHLIST_FILE}")
        return

    df = pd.read_csv(WATCHLIST_FILE)
    if df.empty or "Ticker" not in df.columns:
        print(f"⚠️ No tickers found in {WATCHLIST_FILE}")
        return

    print("\n👀 Updating Watchlist...\n")

    for i, row in df.iterrows():
        ticker = str(row["Ticker"]).strip()
        if not ticker:
            continue

        data = fetch_stock_data(ticker)
        if not data:
            continue

        df.at[i, "Current Price"] = data["Current Price"]
        df.at[i, "Change (%)"] = data["Change (%)"]
        df.at[i, "Last Updated"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        print(f"✅ Updated {ticker}: ₹{data['Current Price']} | {data['Change (%)']}%")

    df.to_csv(WATCHLIST_FILE, index=False)
    print("\n💾 Watchlist updated successfully!\n")

# === MAIN ===
if __name__ == "__main__":
    print("📈 Starting stock update process...\n")

    update_portfolio()
    update_watchlist()

    print("✅ All stock data updated successfully!")
