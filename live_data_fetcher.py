import yfinance as yf
import pandas as pd
import os
import time
from datetime import datetime
import shutil

# ------------------ FOLDERS ------------------
BASE_FOLDER = r"F:/MINOR PROJECT/DATASETS"
HISTORICAL_FOLDER = os.path.join(BASE_FOLDER, "HISTORICAL")
LIVE_FOLDER = os.path.join(BASE_FOLDER, "LIVE")
LIVE_VIEW_FOLDER = os.path.join(LIVE_FOLDER, "LIVE_VIEW")

os.makedirs(HISTORICAL_FOLDER, exist_ok=True)
os.makedirs(LIVE_FOLDER, exist_ok=True)
os.makedirs(LIVE_VIEW_FOLDER, exist_ok=True)

# ------------------ ASSETS ------------------
ASSETS = {
    "GOLD": "GOLDBEES.NS",
    "SILVER": "SILVERBEES.NS"
}

# ------------------ FETCH HISTORICAL DATA ------------------
print("📦 Fetching Historical Data (Yahoo + Investing Style)...")
for asset, symbol in ASSETS.items():
    try:
        # Yahoo + Investing historical (daily)
        data = yf.download(symbol, period="max", interval="1d", auto_adjust=False)

        # Investing-style historical CSV
        investing_csv = os.path.join(HISTORICAL_FOLDER, f"{asset}_INVESTING.csv")
        data.to_csv(investing_csv)
        print(f"✅ [HISTORICAL] {asset}_INVESTING.csv saved ({len(data)} rows)")

        # Yahoo-style historical CSV
        yahoo_csv = os.path.join(HISTORICAL_FOLDER, f"{asset}_YAHOO.csv")
        data.to_csv(yahoo_csv)
        print(f"✅ [HISTORICAL] {asset}_YAHOO.csv saved ({len(data)} rows)")

    except Exception as e:
        print(f"❌ Error fetching historical for {asset}: {e}")

print("✅ Historical data download complete.\n")

# ------------------ SMART LIVE FETCH ------------------
print("🚀 Starting Smart Live Data Tracking...")
print("⏰ Will fetch data only during NSE market hours (Mon–Fri, 9:15 AM – 3:30 PM)\n")

# Store last prices to avoid duplicate writes
last_prices = {asset: None for asset in ASSETS.keys()}

while True:
    now = datetime.now()
    day = now.strftime("%A")
    hour = now.hour
    minute = now.minute

    # Market open check (Mon–Fri, 9:15–15:30)
    if day not in ["Saturday", "Sunday"] and (
        (hour == 9 and minute >= 15) or (9 < hour < 15) or (hour == 15 and minute <= 30)
    ):
        for asset, symbol in ASSETS.items():
            try:
                # Download last 1 day (1-minute interval)
                live_data = yf.download(symbol, period="1d", interval="1m", progress=False)
                if not live_data.empty:
                    latest = live_data.tail(1).copy()
                    price = float(latest["Close"].values[0])

                    # Only log if price changed
                    if last_prices[asset] != price:
                        last_prices[asset] = price
                        latest['FetchedAt'] = datetime.now()
                        latest = latest[['Open','High','Low','Close','Volume','FetchedAt']]

                        # Investing-style live CSV
                        investing_live_csv = os.path.join(LIVE_FOLDER, f"{asset}_INVESTING_LIVE.csv")
                        latest.to_csv(investing_live_csv, mode='a', header=not os.path.exists(investing_live_csv))
                        shutil.copy(investing_live_csv, os.path.join(LIVE_VIEW_FOLDER, f"{asset}_INVESTING_LIVE_VIEW.csv"))

                        # Yahoo-style live CSV
                        yahoo_live_csv = os.path.join(LIVE_FOLDER, f"{asset}_YAHOO_LIVE.csv")
                        latest.to_csv(yahoo_live_csv, mode='a', header=not os.path.exists(yahoo_live_csv))
                        shutil.copy(yahoo_live_csv, os.path.join(LIVE_VIEW_FOLDER, f"{asset}_YAHOO_LIVE_VIEW.csv"))

                        print(f"[{now.strftime('%H:%M:%S')}] ✅ {asset} Updated: ₹{price} | Volume: {latest['Volume'].values[0]}")
                    else:
                        print(f"[{now.strftime('%H:%M:%S')}] {asset} — No price change.")

            except Exception as e:
                print(f"❌ Error fetching live data for {asset}: {e}")

        print("⏳ Waiting 60 seconds for next fetch...\n")
        time.sleep(60)
    else:
        print(f"⏸ Market Closed ({now.strftime('%A %H:%M:%S')}) — Waiting for next session...\n")
        time.sleep(300)  # Sleep 5 mins when market closed
