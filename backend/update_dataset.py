import urllib.request
import json
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os
import glob
import logging

logger = logging.getLogger(__name__)

CSV_PATH = os.path.join(os.path.dirname(__file__), "data", "Bangalore_Real_AQI.csv")
MODELS_DIR = os.path.join(os.path.dirname(__file__), "models")

def calculate_sub_index(cp, breakpoints):
    if pd.isna(cp): return np.nan
    for (bp_low, bp_high, i_low, i_high) in breakpoints:
        if bp_low <= cp <= bp_high:
            return round(((i_high - i_low) / (bp_high - bp_low)) * (cp - bp_low) + i_low)
    last_bp = breakpoints[-1]
    return round(((last_bp[3] - last_bp[2]) / (last_bp[1] - last_bp[0])) * (cp - last_bp[0]) + last_bp[2])

def get_indian_aqi(row):
    pm25_bp = [(0, 30, 0, 50), (30, 60, 51, 100), (60, 90, 101, 200), (90, 120, 201, 300), (120, 250, 301, 400), (250, 1000, 401, 500)]
    pm10_bp = [(0, 50, 0, 50), (50, 100, 51, 100), (100, 250, 101, 200), (250, 350, 201, 300), (350, 430, 301, 400), (430, 1000, 401, 500)]
    no2_bp = [(0, 40, 0, 50), (40, 80, 51, 100), (80, 180, 101, 200), (180, 280, 201, 300), (280, 400, 301, 400), (400, 1000, 401, 500)]
    so2_bp = [(0, 40, 0, 50), (40, 80, 51, 100), (80, 380, 101, 200), (380, 800, 201, 300), (800, 1600, 301, 400), (1600, 3000, 401, 500)]
    co_bp = [(0, 1.0, 0, 50), (1.0, 2.0, 51, 100), (2.0, 10, 101, 200), (10.0, 17, 201, 300), (17.0, 34, 301, 400), (34.0, 100, 401, 500)]
    o3_bp = [(0, 50, 0, 50), (50, 100, 51, 100), (100, 168, 101, 200), (168, 208, 201, 300), (208, 748, 301, 400), (748, 2000, 401, 500)]

    indices = [
        calculate_sub_index(row.get('PM2.5'), pm25_bp),
        calculate_sub_index(row.get('PM10'), pm10_bp),
        calculate_sub_index(row.get('NO2'), no2_bp),
        calculate_sub_index(row.get('SO2'), so2_bp),
        calculate_sub_index(row.get('CO'), co_bp),
        calculate_sub_index(row.get('O3'), o3_bp)
    ]
    valid_indices = [i for i in indices if not pd.isna(i)]
    if not valid_indices: return np.nan
    return max(valid_indices)

def clear_models_cache():
    """Delete all cached models so they are forced to retrain."""
    for f in glob.glob(os.path.join(MODELS_DIR, "*.pkl")):
        try:
            os.remove(f)
            logger.info(f"Deleted cached model: {os.path.basename(f)}")
        except Exception as e:
            logger.error(f"Failed to delete {f}: {e}")

def update_data_on_startup():
    """Check dataset date, fetch missing records up to today, and enforce a 5-year limit."""
    if not os.path.exists(CSV_PATH):
        logger.error(f"Dataset CSV not found at: {CSV_PATH}!")
        return False
        
    try:
        orig_df = pd.read_csv(CSV_PATH)
        orig_df["Date"] = pd.to_datetime(orig_df["Date"]).dt.date
        last_date = orig_df["Date"].max()
        today = datetime.now().date()
        cutoff_date = today - timedelta(days=5 * 365)
        
        start_date = last_date + timedelta(days=1)
        end_date = today
        
        has_new_data = False
        if start_date <= end_date:
            logger.info(f"Dataset missing dates. Fetching from {start_date} to {end_date}...")
            url = f"https://air-quality-api.open-meteo.com/v1/air-quality?latitude=12.9716&longitude=77.5946&start_date={start_date}&end_date={end_date}&hourly=pm10,pm2_5,carbon_monoxide,nitrogen_dioxide,sulphur_dioxide,ozone"
            
            try:
                with urllib.request.urlopen(url) as response:
                    data = json.loads(response.read().decode())
            except Exception as e:
                logger.error(f"Failed to fetch data from Open-Meteo: {e}")
                return False
                
            hourly = data.get("hourly", {})
            if hourly.get("time"):
                df = pd.DataFrame({
                    "time": pd.to_datetime(hourly["time"]),
                    "PM10": hourly.get("pm10", []),
                    "PM2.5": hourly.get("pm2_5", []),
                    "CO": hourly.get("carbon_monoxide", []),
                    "NO2": hourly.get("nitrogen_dioxide", []),
                    "SO2": hourly.get("sulphur_dioxide", []),
                    "O3": hourly.get("ozone", [])
                })
                
                # Convert CO from ug/m3 to mg/m3
                df["CO"] = df["CO"] / 1000.0
                
                df["Date"] = df["time"].dt.date
                daily_df = df.groupby("Date").mean().reset_index()
                daily_df = daily_df.drop(columns=["time"])
                
                daily_df["AQI"] = daily_df.apply(get_indian_aqi, axis=1)
                final_df = daily_df[["Date", "AQI", "PM2.5", "PM10", "NO2", "SO2", "CO", "O3"]].copy()
                
                orig_df = pd.concat([orig_df, final_df])
                has_new_data = True
            else:
                logger.info("No new data returned by the API.")
        
        # Enforce maximum 5 years of data
        orig_len = len(orig_df)
        combined_df = orig_df.drop_duplicates(subset=["Date"], keep="last").sort_values("Date")
        combined_df = combined_df[combined_df["Date"] >= cutoff_date]
        
        # If data is added or pruned out, save the file and clear cache
        if has_new_data or len(combined_df) != orig_len:
            combined_df.to_csv(CSV_PATH, index=False)
            logger.info(f"Dataset updated. New total rows: {len(combined_df)}")
            logger.info("Clearing model cache to force retraining on new data...")
            clear_models_cache()
            return True
        else:
            logger.info("Dataset is already perfectly up to date and pruned.")
            return False
        
    except Exception as e:
        logger.error(f"Error during dataset update: {e}")
        return False

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    update_data_on_startup()
