import yfinance as yf
import pandas as pd
from datetime import datetime

# --- Helper: Format large numbers like Market Cap ---
def format_market_cap(value):
    if pd.isna(value):
        return "N/A"
    value = float(value)
    if value >= 1e7:
        return f"{value/1e7:.0f}"
    elif value >= 1e5:
        return f"{value/1e5:.1f}"
    else:
        return str(round(value, 2))

# --- Function to fetch detailed stock data ---
def get_stock_details(ticker):
    try:
        stock = yf.Ticker(ticker)
        info = stock.info

        data = {
            "Ticker": ticker.upper(),
            "Company Name": info.get("longName", "N/A"),
            "Sector": info.get("sector", "N/A"),
            "Current Price": round(info.get("currentPrice", 0), 2),
            "Change (₹)": round(info.get("currentPrice", 0) - info.get("previousClose", 0), 2)
                            if info.get("previousClose") else "N/A",
            "Change (%)": f"{round(((info.get('currentPrice', 0) - info.get('previousClose', 0)) / info.get('previousClose', 1)) * 100, 2)}%"
                            if info.get("previousClose") else "N/A",
            "Market Cap (₹ Cr)": format_market_cap(info.get("marketCap", 0) / 1e7 if info.get("marketCap") else 0),
            "PE Ratio": round(info.get("trailingPE", 0), 2) if info.get("trailingPE") else "N/A",
            "52W High / Low": f"{round(info.get('fiftyTwoWeekHigh', 0), 2)} / {round(info.get('fiftyTwoWeekLow', 0), 2)}",
            "Dividend Yield (%)": round(info.get("dividendYield", 0) * 100, 2) if info.get("dividendYield") else "N/A",
            "Last Updated": datetime.now().strftime("%Y-%m-%d %H:%M")
        }

        return data

    except Exception as e:
        print(f"⚠️ Error fetching data for {ticker}: {e}")
        return None


# --- Test it ---
if __name__ == "__main__":
    ticker = input("Enter stock symbol (e.g., HDFCBANK.NS): ").strip()
    details = get_stock_details(ticker)
    if details:
        print("\n✅ Stock Details Fetched Successfully!\n")
        for key, value in details.items():
            print(f"{key:25}: {value}")
