import os
import sys
import httpx
import pandas as pd
from datetime import datetime, timedelta

# CPCB NAQI Breakpoints
# Structure: [Good, Satisfactory, Moderate, Poor, Very Poor, Severe]
# Tuples of (C_low, C_high, I_low, I_high)
BREAKPOINTS = {
    'PM2.5': [(0, 30, 0, 50), (30, 60, 51, 100), (60, 90, 101, 200), (90, 120, 201, 300), (120, 250, 301, 400), (250, 1000, 401, 500)],
    'PM10': [(0, 50, 0, 50), (50, 100, 51, 100), (100, 250, 101, 200), (250, 350, 201, 300), (350, 430, 301, 400), (430, 1000, 401, 500)],
    'NO2': [(0, 40, 0, 50), (40, 80, 51, 100), (80, 180, 101, 200), (180, 280, 201, 300), (280, 400, 301, 400), (400, 1000, 401, 500)],
    'O3': [(0, 50, 0, 50), (50, 100, 51, 100), (100, 168, 101, 200), (168, 208, 201, 300), (208, 748, 301, 400), (748, 2000, 401, 500)],
    'CO': [(0, 1.0, 0, 50), (1.0, 2.0, 51, 100), (2.0, 10, 101, 200), (10.0, 17, 201, 300), (17.0, 34, 301, 400), (34, 100, 401, 500)],
    'SO2': [(0, 40, 0, 50), (40, 80, 51, 100), (80, 380, 101, 200), (380, 800, 201, 300), (800, 1600, 301, 400), (1600, 3000, 401, 500)]
}

def calc_sub_index(concentration, pollutant):
    if pd.isna(concentration) or concentration < 0:
        return 0
    # For CO, convert from μg/m³ to mg/m³ for formula (Open-Meteo gives μg/m³)
    if pollutant == 'CO':
        concentration = concentration / 1000.0

    bps = BREAKPOINTS.get(pollutant, [])
    for (c_low, c_high, i_low, i_high) in bps:
        if c_low <= concentration <= c_high:
            return ((i_high - i_low) / (c_high - c_low)) * (concentration - c_low) + i_low
    # If off the charts, extrapolate from last bin
    last_bp = bps[-1]
    return ((last_bp[3] - last_bp[2]) / (last_bp[1] - last_bp[0])) * (concentration - last_bp[0]) + last_bp[2]

def fetch_openmeteo_data():
    today_dt = datetime.now()
    start_dt = today_dt - timedelta(days=5 * 365)
    start_date = start_dt.strftime('%Y-%m-%d')
    today = today_dt.strftime('%Y-%m-%d')
    url = f"https://air-quality-api.open-meteo.com/v1/air-quality?latitude=12.9716&longitude=77.5946&hourly=pm10,pm2_5,nitrogen_dioxide,sulphur_dioxide,carbon_monoxide,ozone&start_date={start_date}&end_date={today}&timezone=Asia%2FKolkata"
    
    print(f"Fetching from {url}...")
    resp = httpx.get(url, timeout=30.0)
    resp.raise_for_status()
    data = resp.json()
    
    hourly = data['hourly']
    df = pd.DataFrame({
        'Date': pd.to_datetime(hourly['time']),
        'PM10': hourly['pm10'],
        'PM2.5': hourly['pm2_5'],
        'NO2': hourly['nitrogen_dioxide'],
        'SO2': hourly['sulphur_dioxide'],
        'CO': hourly['carbon_monoxide'], # μg/m³
        'O3': hourly['ozone'],
    })
    
    # Drop rows where everything is NaN (future hours)
    df = df.dropna(subset=['PM10', 'PM2.5', 'NO2', 'SO2', 'CO', 'O3'], how='all')
    
    # Resample to daily averages
    # Convert 'Date' to just date
    df['Date'] = df['Date'].dt.date
    daily_df = df.groupby('Date').mean().reset_index()
    
    # Calculate AQI
    aqi_values = []
    for _, row in daily_df.iterrows():
        i_pm25 = calc_sub_index(row['PM2.5'], 'PM2.5')
        i_pm10 = calc_sub_index(row['PM10'], 'PM10')
        i_no2 = calc_sub_index(row['NO2'], 'NO2')
        i_so2 = calc_sub_index(row['SO2'], 'SO2')
        i_co = calc_sub_index(row['CO'], 'CO')
        i_o3 = calc_sub_index(row['O3'], 'O3')
        
        # Max of sub-indices is the overall AQI
        overall_aqi = max(i_pm25, i_pm10, i_no2, i_so2, i_co, i_o3)
        aqi_values.append(round(overall_aqi, 2))
        
    daily_df.insert(1, 'AQI', aqi_values)
    
    # Round other columns
    for col in ['PM10', 'PM2.5', 'NO2', 'SO2', 'CO', 'O3']:
        daily_df[col] = daily_df[col].round(2)
        
    # Convert CO back to string/float representation normally (we'll keep μg/m³ in CSV for consistency, or mg/m³?)
    # Original dataset has CO in mg/m³ (mostly 0.5-2.0 values). Open-Meteo gives ~500-1000 μg/m³.
    # Let's convert CO to mg/m³ in the CSV so it matches our UI units (mg/m³)
    daily_df['CO'] = (daily_df['CO'] / 1000.0).round(3)
    
    # Ensure Date column is formatted string
    daily_df['Date'] = pd.to_datetime(daily_df['Date']).dt.strftime('%Y-%m-%d')
    
    # Export
    out_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'Bangalore_Real_AQI.csv')
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    daily_df.to_csv(out_path, index=False)
    print(f"Saved {len(daily_df)} days of real data to {out_path}")
    print(f"Max AQI: {daily_df['AQI'].max()}, Min AQI: {daily_df['AQI'].min()}, Avg AQI: {daily_df['AQI'].mean():.2f}")

if __name__ == "__main__":
    fetch_openmeteo_data()
