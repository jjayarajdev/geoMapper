#!/usr/bin/env python3
"""
Convert CSV properties to JSON format for map integration
"""

import pandas as pd
import json
import re

def clean_price(price_str):
    """Convert price string to numeric value"""
    if pd.isna(price_str):
        return None

    price_str = str(price_str).replace('₹', '').strip()

    # Handle Crore
    if 'Cr' in price_str or 'Crore' in price_str:
        value = float(re.findall(r'[\d.]+', price_str)[0])
        return f"₹{value} Cr"
    # Handle Lakh
    elif 'L' in price_str or 'Lakh' in price_str:
        value = float(re.findall(r'[\d.]+', price_str)[0])
        return f"₹{value} L"

    return price_str

def extract_bhk(property_title):
    """Extract BHK information from property title"""
    if pd.isna(property_title):
        return None

    match = re.search(r'(\d+)\s*BHK', str(property_title))
    if match:
        return f"{match.group(1)} BHK"
    return None

def main():
    print("📊 Converting CSV to JSON...\n")

    # Read CSV
    df = pd.read_csv("data/properties_with_coordinates.csv")

    # Filter only geocoded properties
    df = df[df['geocoded'] == True].copy()

    print(f"✅ Loaded {len(df)} geocoded properties")
    print(f"  • Bangalore: {len(df[df['city'] == 'Bangalore'])}")
    print(f"  • Hyderabad: {len(df[df['city'] == 'Hyderabad'])}\n")

    # Create property objects
    properties = []

    for idx, row in df.iterrows():
        # Extract area name (last part before city)
        location_parts = str(row['Location']).split(',')
        area = location_parts[-2].strip() if len(location_parts) > 1 else location_parts[0]

        property_obj = {
            'id': idx + 1,
            'name': str(row['Name']),
            'city': row['city'],
            'area': area,
            'location': str(row['Location']),
            'price': clean_price(row['Price']),
            'bhk': extract_bhk(row['Property Title']),
            'totalArea': str(row['Total_Area']) if not pd.isna(row['Total_Area']) else None,
            'pricePerSqft': str(row['Price_per_SQFT']) if not pd.isna(row['Price_per_SQFT']) else None,
            'baths': str(row['Baths']) if not pd.isna(row['Baths']) else None,
            'balcony': str(row['Balcony']) if not pd.isna(row['Balcony']) else None,
            'description': str(row['Description'])[:200] + '...' if not pd.isna(row['Description']) else None,
            'coordinates': {
                'lat': float(row['latitude']),
                'lng': float(row['longitude'])
            }
        }

        properties.append(property_obj)

    # Create final JSON structure
    output = {
        'metadata': {
            'totalProperties': len(properties),
            'cities': {
                'Bangalore': len([p for p in properties if p['city'] == 'Bangalore']),
                'Hyderabad': len([p for p in properties if p['city'] == 'Hyderabad'])
            },
            'lastUpdated': '2024-09-30',
            'source': 'Kaggle - Real Estate Data from 7 Indian Cities'
        },
        'properties': properties
    }

    # Save to JSON file
    output_file = 'data/properties.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print(f"💾 Saved to: {output_file}")
    print(f"📊 Total properties: {len(properties)}")

    # Show sample
    print("\n📍 Sample Properties (first 3):")
    for prop in properties[:3]:
        print(f"\n  • {prop['name']}")
        print(f"    City: {prop['city']}, Area: {prop['area']}")
        print(f"    Price: {prop['price']}, BHK: {prop['bhk']}")
        print(f"    Coordinates: ({prop['coordinates']['lat']}, {prop['coordinates']['lng']})")

    print("\n✅ Conversion complete!")

if __name__ == "__main__":
    main()
