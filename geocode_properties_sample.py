#!/usr/bin/env python3
"""
Geocoding script (SAMPLE VERSION) - processes limited properties for testing
"""

import pandas as pd
import requests
import json
import time
import re
from typing import Optional, Tuple

def get_api_key():
    with open('config.js', 'r') as f:
        content = f.read()
        match = re.search(r"apiKey:\s*'([^']+)'", content)
        if match:
            return match.group(1)
    return None

def geocode_location(location: str, api_key: str) -> Optional[Tuple[float, float]]:
    base_url = "https://maps.googleapis.com/maps/api/geocode/json"
    params = {'address': location, 'key': api_key}

    try:
        response = requests.get(base_url, params=params)
        response.raise_for_status()
        data = response.json()

        if data['status'] == 'OK' and len(data['results']) > 0:
            location_data = data['results'][0]['geometry']['location']
            return (location_data['lat'], location_data['lng'])
        else:
            print(f"  ⚠️  Failed: {location[:40]}... (Status: {data.get('status')})")
            return None
    except Exception as e:
        print(f"  ❌ Error: {str(e)}")
        return None

def main():
    # Configuration
    SAMPLE_SIZE_PER_CITY = 50  # Adjust this number

    print("🚀 Starting Geocoding Process (SAMPLE MODE)\n")

    api_key = get_api_key()
    if not api_key:
        print("❌ Could not read API key from config.js")
        return

    print(f"✅ API Key loaded\n")

    # Read the dataset
    print("📂 Reading Real Estate Data...")
    df = pd.read_csv("archive/Real Estate Data V21.csv")
    print(f"✅ Loaded {len(df)} properties\n")

    # Filter for Bangalore and Hyderabad
    print("🔍 Filtering for Bangalore and Hyderabad...")
    bangalore = df[df['Location'].str.contains('Bangalore|Bengaluru', case=False, na=False)].copy()
    hyderabad = df[df['Location'].str.contains('Hyderabad', case=False, na=False)].copy()

    print(f"  • Bangalore total: {len(bangalore)} properties")
    print(f"  • Hyderabad total: {len(hyderabad)} properties")

    # Take sample from each
    bangalore_sample = bangalore.head(SAMPLE_SIZE_PER_CITY)
    hyderabad_sample = hyderabad.head(SAMPLE_SIZE_PER_CITY)

    filtered_df = pd.concat([bangalore_sample, hyderabad_sample]).reset_index(drop=True)
    print(f"  • Sample size: {len(filtered_df)} properties ({SAMPLE_SIZE_PER_CITY} per city)\n")

    # Add columns for coordinates
    filtered_df['latitude'] = None
    filtered_df['longitude'] = None
    filtered_df['geocoded'] = False
    filtered_df['city'] = filtered_df['Location'].apply(
        lambda x: 'Bangalore' if 'Bangalore' in x or 'Bengaluru' in x else 'Hyderabad'
    )

    # Geocode each property
    print("🌍 Starting Geocoding...\n")

    success_count = 0
    fail_count = 0

    for idx, row in filtered_df.iterrows():
        location = row['Location']
        print(f"[{idx+1}/{len(filtered_df)}] Geocoding: {location[:60]}...")

        coords = geocode_location(location, api_key)

        if coords:
            filtered_df.at[idx, 'latitude'] = coords[0]
            filtered_df.at[idx, 'longitude'] = coords[1]
            filtered_df.at[idx, 'geocoded'] = True
            print(f"  ✅ Success: ({coords[0]:.6f}, {coords[1]:.6f})")
            success_count += 1
        else:
            fail_count += 1

        time.sleep(0.15)  # Rate limiting

    print(f"\n✅ Geocoding Complete!")
    print(f"  • Successfully geocoded: {success_count}")
    print(f"  • Failed: {fail_count}")
    print(f"  • Success rate: {(success_count/len(filtered_df)*100):.1f}%\n")

    # Save to CSV
    output_file = "data/properties_with_coordinates.csv"
    filtered_df.to_csv(output_file, index=False)
    print(f"💾 Saved to: {output_file}\n")

    # Generate summary
    print("📊 Summary:")
    print(f"  • Bangalore (geocoded): {len(filtered_df[(filtered_df['city'] == 'Bangalore') & (filtered_df['geocoded'] == True)])}")
    print(f"  • Hyderabad (geocoded): {len(filtered_df[(filtered_df['city'] == 'Hyderabad') & (filtered_df['geocoded'] == True)])}")

    # Show sample
    print("\n📍 Sample Geocoded Properties:")
    sample = filtered_df[filtered_df['geocoded'] == True][['Name', 'city', 'Price', 'latitude', 'longitude']].head(5)
    print(sample.to_string(index=False))

if __name__ == "__main__":
    main()
