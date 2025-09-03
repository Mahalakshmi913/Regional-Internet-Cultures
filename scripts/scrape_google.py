# scrape_google_full.py
# Scrapes Google Trends for regional brand interest (by region + over time)

from pytrends.request import TrendReq
import pandas as pd
import os
import time

def scrape_google_full():
    os.makedirs("data", exist_ok=True)

    pytrends = TrendReq(hl='en-US', tz=330)

    # Brands + regional queries
    queries = [
        ("Zomato", "Zomato"), ("Zomato", "Zomato Tamil"), ("Zomato", "Zomato Bengali"), ("Zomato", "Zomato Marathi"),
        ("Swiggy", "Swiggy"), ("Swiggy", "Swiggy Tamil"), ("Swiggy", "Swiggy Bengali"), ("Swiggy", "Swiggy Marathi"),
        ("Cadbury", "Cadbury"), ("Cadbury", "Cadbury Tamil"), ("Cadbury", "Cadbury Bengali"), ("Cadbury", "Cadbury Marathi")
    ]

    all_region_data = []
    all_time_data = []

    for brand, query in queries:
        try:
            print(f"Fetching Google Trends for '{query}'...")
            pytrends.build_payload([query], timeframe='2024-01-01 2024-08-31', geo='IN')
            time.sleep(5)

            # Region-level interest
            region_data = pytrends.interest_by_region(resolution='REGION')
            region_data.reset_index(inplace=True)
            region_data['Brand'] = brand
            region_data['Query'] = query
            all_region_data.append(region_data)

            # Time-series interest
            time_data = pytrends.interest_over_time()
            if not time_data.empty:
                time_data.reset_index(inplace=True)
                time_data['Brand'] = brand
                time_data['Query'] = query
                all_time_data.append(time_data)

        except Exception as e:
            print(f"Error fetching '{query}': {e}")

    # Combine and save
    if all_region_data:
        df_region = pd.concat(all_region_data, ignore_index=True)
        df_region.to_csv("data/google_trends_region.csv", index=False)
    if all_time_data:
        df_time = pd.concat(all_time_data, ignore_index=True)
        df_time.to_csv("data/google_trends_time.csv", index=False)

    print("Google Trends data saved (region + time).")

if __name__ == "__main__":
    scrape_google_full()
