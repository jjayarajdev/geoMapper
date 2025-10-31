#!/usr/bin/env python3
"""
Building Data Processor for CBRE Platform
Converts Microsoft/OSM building data to web-ready GeoJSON
"""

import json
import sys
from pathlib import Path

def process_osm_buildings(input_file, output_file, simplify=True):
    """
    Process OSM Overpass API JSON output to clean GeoJSON

    Args:
        input_file: Path to OSM JSON file
        output_file: Path to output GeoJSON file
        simplify: If True, reduce coordinate precision (smaller files)
    """
    print(f"📖 Reading {input_file}...")

    try:
        with open(input_file, 'r') as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"❌ File not found: {input_file}")
        return False
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON: {e}")
        return False

    print(f"📊 Found {len(data.get('elements', []))} elements")

    # Convert to GeoJSON Feature Collection
    features = []

    for element in data.get('elements', []):
        if element['type'] == 'way':
            # Extract coordinates
            coords = [[node['lon'], node['lat']] for node in element.get('geometry', [])]

            if len(coords) < 3:
                continue

            # Close polygon if not closed
            if coords[0] != coords[-1]:
                coords.append(coords[0])

            # Simplify coordinates (reduce precision)
            if simplify:
                coords = [[round(c[0], 6), round(c[1], 6)] for c in coords]

            # Extract properties
            tags = element.get('tags', {})
            properties = {
                'id': element['id'],
                'building': tags.get('building', 'yes'),
                'height': tags.get('height'),
                'levels': tags.get('building:levels'),
                'name': tags.get('name')
            }

            # Estimate height if not provided
            if not properties['height'] and properties['levels']:
                try:
                    properties['height'] = int(properties['levels']) * 3  # 3m per floor
                except:
                    properties['height'] = 15  # Default
            elif not properties['height']:
                properties['height'] = 15  # Default 5 floors

            # Create feature
            feature = {
                'type': 'Feature',
                'geometry': {
                    'type': 'Polygon',
                    'coordinates': [coords]
                },
                'properties': properties
            }

            features.append(feature)

    # Create GeoJSON
    geojson = {
        'type': 'FeatureCollection',
        'features': features
    }

    print(f"✅ Processed {len(features)} buildings")

    # Write output
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_file, 'w') as f:
        json.dump(geojson, f, separators=(',', ':'))

    file_size = output_path.stat().st_size
    print(f"💾 Saved to {output_file} ({file_size / 1024:.1f} KB)")

    return True


def create_sample_data():
    """Create sample building data for testing"""
    print("🏗️  Creating sample building data...")

    # Sample buildings in Bangalore area
    features = []

    base_lat = 12.9716
    base_lng = 77.5946

    for i in range(100):
        # Create grid of buildings
        row = i // 10
        col = i % 10

        lat = base_lat + (row * 0.001)
        lng = base_lng + (col * 0.001)

        # Create building polygon (50m x 50m approx)
        coords = [
            [lng, lat],
            [lng + 0.0005, lat],
            [lng + 0.0005, lat + 0.0005],
            [lng, lat + 0.0005],
            [lng, lat]
        ]

        feature = {
            'type': 'Feature',
            'geometry': {
                'type': 'Polygon',
                'coordinates': [coords]
            },
            'properties': {
                'id': i,
                'building': 'residential' if i % 3 == 0 else 'commercial',
                'height': 10 + (i % 5) * 5,
                'levels': 3 + (i % 5),
                'name': f'Building {i+1}'
            }
        }

        features.append(feature)

    geojson = {
        'type': 'FeatureCollection',
        'features': features
    }

    output_file = 'data/sample_buildings.geojson'
    Path('data').mkdir(exist_ok=True)

    with open(output_file, 'w') as f:
        json.dump(geojson, f, separators=(',', ':'))

    print(f"✅ Created {len(features)} sample buildings")
    print(f"💾 Saved to {output_file}")

    return True


def main():
    """Main processing function"""
    print("🏙️  CBRE Building Data Processor")
    print("=" * 50)
    print()

    # Check for input files
    raw_dir = Path('building_data/raw')

    if not raw_dir.exists():
        print("📁 building_data/raw/ directory not found")
        print()
        print("Options:")
        print("1. Create sample data for testing")
        print("2. Exit and run download_buildings.sh first")
        print()
        choice = input("Enter choice (1-2): ").strip()

        if choice == '1':
            create_sample_data()
            return
        else:
            print("ℹ️  Run ./download_buildings.sh to download building data first")
            return

    # Find OSM JSON files
    osm_files = list(raw_dir.glob('*_osm.json'))

    if not osm_files:
        print("⚠️  No OSM building files found in building_data/raw/")
        print()
        print("Creating sample data instead...")
        create_sample_data()
        return

    print(f"📂 Found {len(osm_files)} OSM building file(s)")
    print()

    for osm_file in osm_files:
        city_name = osm_file.stem.replace('_buildings_osm', '')
        output_file = f'data/{city_name}_buildings.geojson'

        print(f"🏙️  Processing {city_name}...")
        success = process_osm_buildings(osm_file, output_file)

        if success:
            print(f"✅ {city_name} done!")
        print()

    print("🎉 All done!")
    print()
    print("Next steps:")
    print("1. Check data/ folder for GeoJSON files")
    print("2. Open index.html to see buildings on map")


if __name__ == '__main__':
    main()
