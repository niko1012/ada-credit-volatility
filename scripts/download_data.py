from pathlib import Path
from shutil import copyfile

import pandas as pd
import requests


PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_FOLDER = PROJECT_DIR / "data" / "raw"
EBP_SNAPSHOT = PROJECT_DIR / "data" / "snapshots" / "ebp.csv"

if not EBP_SNAPSHOT.is_file():
    raise FileNotFoundError("Missing EBP snapshot at data/snapshots/ebp.csv")

DATA_FOLDER.mkdir(parents=True, exist_ok=True)

# Include December 1989 to calculate the first return of January 1990.
start_date = pd.Timestamp("1989-12-01", tz="UTC")
end_date = pd.Timestamp("2026-01-01", tz="UTC")

url = "https://query1.finance.yahoo.com/v8/finance/chart/%5EGSPC"

parameters = {
    "period1": int(start_date.timestamp()),
    "period2": int(end_date.timestamp()),
    "interval": "1d",
}

response = requests.get(
    url,
    params=parameters,
    headers={"User-Agent": "Mozilla/5.0"},
    timeout=30,
)
response.raise_for_status()

# Extract daily dates and closing levels from Yahoo Finance.
result = response.json()["chart"]["result"][0]

sp500 = pd.DataFrame({
    "Date": pd.to_datetime(
        result["timestamp"], unit="s", utc=True
    ).strftime("%Y-%m-%d"),
    "Close": result["indicators"]["quote"][0]["close"],
})

sp500 = sp500.sort_values("Date")
sp500.to_csv(DATA_FOLDER / "sp500.csv", index=False)

print("S&P 500 data saved.")
print("Number of observations:", len(sp500))
print(sp500.head())
print(sp500.tail())

# Download the VIX dataset.
vix_url = (
    "https://cdn-api.cboe.com/api/global/us_indices/"
    "daily_prices/VIX_History.csv"
)
response = requests.get(vix_url, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
response.raise_for_status()

vix_path = DATA_FOLDER / "vix.csv"
vix_path.write_bytes(response.content)
vix = pd.read_csv(vix_path)

print("\nDataset: vix.csv")
print("Number of observations:", len(vix))
print(vix.head(2))
print(vix.tail(2))

# The Federal Reserve Board revises past EBP estimates. Use the original
# file with observations through October 2026 for every run.
# Source: https://www.federalreserve.gov/econres/notes/feds-notes/ebp_csv.csv
ebp = pd.read_csv(EBP_SNAPSHOT)
copyfile(EBP_SNAPSHOT, DATA_FOLDER / "ebp.csv")

print("\nDataset: ebp.csv (saved snapshot)")
print("Number of observations:", len(ebp))
print(ebp.head(2))
print(ebp.tail(2))
