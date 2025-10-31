#!/usr/bin/env python3
"""
Geocoding script to add latitude/longitude coordinates to real estate data
using Google Geocoding API from the config.js file
"""

import pandas as pd
import requests
import json
import time
import re
from typing import Optional, Tuple

# Read API key from config.js
def get_api_key():
    with open('config.js', 'r') as f:
        content = f.read()
        # Extract API key using regex
        match = re.search(r"apiKey:\s*'([^']+)'", content)
        if match:
            return match.group(1)
    return None

def geocode_location(location: str, api_key: str) -> Optional[Tuple[float, float]]:
    """
    Geocode a location string to lat/lng using Google Geocoding API
    Returns (lat, lng) tuple or None if geocoding fails
    """
    base_url = "https://maps.googleapis.com/maps/api/geocode/json"

    params = {
        'address': location,
        'key': api_key
    }

    try:
        response = requests.get(base_url, params=params)
        response.raise_for_status()
        data = response.json()

        if data['status'] == 'OK' and len(data['results']) > 0:
            location_data = data['results'][0]['geometry']['location']
            return (location_data['lat'], location_data['lng'])
        else:
            print(f"  ⚠️  Geocoding failed for: {location[:50]}... (Status: {data.get('status')})")
            return None

    except Exception as e:
        print(f"  ❌ Error geocoding {location[:50]}...: {str(e)}")
        return None

def main():
    print("🚀 Starting Geocoding Process\n")

    # Get API key
    api_key = get_api_key()
    if not api_key:
        print("❌ Could not read API key from config.js")
        return

    print(f"✅ API Key loaded: {api_key[:10]}...\n")

    # Read the dataset
    print("📂 Reading Real Estate Data...")
    df = pd.read_csv("archive/Real Estate Data V21.csv")
    print(f"✅ Loaded {len(df)} properties\n")

    # Filter for Bangalore and Hyderabad
    print("🔍 Filtering for Bangalore and Hyderabad...")
    bangalore = df[df['Location'].str.contains('Bangalore|Bengaluru', case=False, na=False)].copy()
    hyderabad = df[df['Location'].str.contains('Hyderabad', case=False, na=False)].copy()

    print(f"  • Bangalore: {len(bangalore)} properties")
    print(f"  • Hyderabad: {len(hyderabad)} properties")

    # Combine for processing
    filtered_df = pd.concat([bangalore, hyderabad]).reset_index(drop=True)
    print(f"  • Total to process: {len(filtered_df)} properties\n")

    # Add columns for coordinates
    filtered_df['latitude'] = None
    filtered_df['longitude'] = None
    filtered_df['geocoded'] = False

    # Geocode each property
    print("🌍 Starting Geocoding (this may take a while)...\n")

    success_count = 0
    fail_count = 0

    for idx, row in filtered_df.iterrows():
        location = row['Location']

        # Show progress every 50 items
        if idx % 50 == 0:
            print(f"Progress: {idx}/{len(filtered_df)} ({(idx/len(filtered_df)*100):.1f}%)")

        # Geocode
        coords = geocode_location(location, api_key)

        if coords:
            filtered_df.at[idx, 'latitude'] = coords[0]
            filtered_df.at[idx, 'longitude'] = coords[1]
            filtered_df.at[idx, 'geocoded'] = True
            success_count += 1
        else:
            fail_count += 1

        # Respect API rate limits (Google allows ~50 requests per second, but be conservative)
        time.sleep(0.1)  # 10 requests per second

    print(f"\n✅ Geocoding Complete!")
    print(f"  • Successfully geocoded: {success_count}")
    print(f"  • Failed: {fail_count}")
    print(f"  • Success rate: {(success_count/len(filtered_df)*100):.1f}%\n")

    # Save to CSV
    output_file = "data/properties_with_coordinates.csv"
    filtered_df.to_csv(output_file, index=False)
    print(f"💾 Saved to: {output_file}\n")

    # Generate summary statistics
    print("📊 Summary Statistics:")
    print(f"  • Total properties: {len(filtered_df)}")
    print(f"  • Geocoded: {filtered_df['geocoded'].sum()}")
    print(f"  • Bangalore (geocoded): {filtered_df[filtered_df['Location'].str.contains('Bangalore|Bengaluru', case=False)]['geocoded'].sum()}")
    print(f"  • Hyderabad (geocoded): {filtered_df[filtered_df['Location'].str.contains('Hyderabad', case=False)]['geocoded'].sum()}")

    # Show sample of geocoded data
    print("\n📍 Sample Geocoded Properties:")
    sample = filtered_df[filtered_df['geocoded'] == True][['Name', 'Location', 'Price', 'latitude', 'longitude']].head(5)
    print(sample.to_string(index=False))

if __name__ == "__main__":
    main()
