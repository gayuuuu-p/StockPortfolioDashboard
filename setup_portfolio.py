import os
import csv
from datetime import datetime

# === Base directory for your project ===
base_path = r"C:\StockPortfolioDashboard"

# === Subfolders and files ===
folders = ["data", "history"]
files = {
    "data": ["portfolio.csv", "watchlist.csv"],
    "history": []
}

# === Column headers for CSVs ===
portfolio_headers = [
    "Ticker", "Company Name", "Sector", "Quantity", "Buy Price", "Investment (Cost)",
    "Current Price", "Total Value", "Profit/Loss (₹)", "Change (%)",
    "Market Cap (₹ Cr)", "52 Week High", "52 Week Low",
    "PE Ratio", "Dividend Yield (%)", "Last Updated"
]

watchlist_headers = [
    "Ticker", "Company Name", "Sector", "Current Price",
    "Change (₹)", "Change (%)", "Market Cap (₹ Cr)",
    "PE Ratio", "52W High / Low", "Dividend Yield (%)", "Last Updated"
]

headers = {
    "portfolio.csv": portfolio_headers,
    "watchlist.csv": watchlist_headers
}

# === Create folders ===
os.makedirs(base_path, exist_ok=True)
print(f"📁 Main folder: {base_path}")

for folder in folders:
    folder_path = os.path.join(base_path, folder)
    os.makedirs(folder_path, exist_ok=True)
    print(f"📂 Created subfolder: {folder_path}")

    for file in files[folder]:
        file_path = os.path.join(folder_path, file)
        if not os.path.exists(file_path) or os.path.getsize(file_path) == 0:
            with open(file_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(headers[file])
            print(f"📄 Created new CSV: {file_path}")
        else:
            print(f"⚠️ File already exists: {file_path}")

print("✅ All folders and CSVs ready!")

# === Optional: confirm structure visually ===
print("\n🔍 Portfolio columns:")
for col in portfolio_headers:
    print(f"   - {col}")

print("\n🔍 Watchlist columns:")
for col in watchlist_headers:
    print(f"   - {col}")

print(f"\n✨ Setup complete on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
