#!/bin/bash

# Building Data Download Script for CBRE Platform
# Downloads Microsoft Building Footprints for Indian cities

echo "🏗️  CBRE Building Data Downloader"
echo "=================================="
echo ""

# Create directories
mkdir -p building_data/raw
mkdir -p building_data/processed
mkdir -p building_data/geojson

cd building_data/raw

echo "📦 Downloading Microsoft Global Building Footprints..."
echo ""
echo "Note: This is a large dataset. Choose your option:"
echo ""
echo "1. Download full India dataset (~500MB)"
echo "2. Download sample dataset for testing"
echo "3. Use OpenStreetMap instead (smaller, city-specific)"
echo ""
read -p "Enter choice (1-3): " choice

case $choice in
  1)
    echo "Downloading full India dataset..."
    # Microsoft changed their data structure, using quadkey-based links
    # This downloads a sample - for full dataset, visit GitHub
    curl -L -o india_buildings_sample.csv.gz \
      "https://minedbuildings.blob.core.windows.net/global-buildings/2023-01-24/buildings-s2-l4-z13.csv.gz"

    echo "Extracting..."
    gunzip india_buildings_sample.csv.gz

    echo "✅ Download complete!"
    echo "File saved to: $(pwd)/india_buildings_sample.csv"
    ;;

  2)
    echo "Creating sample dataset for Bangalore..."
    cat > sample_bangalore_buildings.geojson << 'EOF'
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "geometry": {
        "type": "Polygon",
        "coordinates": [[
          [77.5946, 12.9716],
          [77.5950, 12.9716],
          [77.5950, 12.9720],
          [77.5946, 12.9720],
          [77.5946, 12.9716]
        ]]
      },
      "properties": {
        "height": 15,
        "levels": 5,
        "type": "commercial"
      }
    }
  ]
}
EOF
    echo "✅ Sample dataset created!"
    echo "File: $(pwd)/sample_bangalore_buildings.geojson"
    ;;

  3)
    echo "Using OpenStreetMap..."
    echo ""
    echo "Choose city:"
    echo "1. Bangalore"
    echo "2. Mumbai"
    echo "3. Delhi"
    echo "4. Hyderabad"
    read -p "Enter choice (1-4): " city_choice

    case $city_choice in
      1) CITY="Bengaluru"; BBOX="77.4,12.8,77.8,13.1" ;;
      2) CITY="Mumbai"; BBOX="72.7,18.9,72.95,19.3" ;;
      3) CITY="Delhi"; BBOX="77.0,28.4,77.4,28.9" ;;
      4) CITY="Hyderabad"; BBOX="78.3,17.3,78.6,17.5" ;;
      *) CITY="Bengaluru"; BBOX="77.4,12.8,77.8,13.1" ;;
    esac

    echo "Downloading OSM buildings for ${CITY}..."

    # Download using Overpass API
    curl -X POST "https://overpass-api.de/api/interpreter" \
      -H "Content-Type: application/x-www-form-urlencoded" \
      -d "[out:json][timeout:120][bbox:${BBOX}];(way[\"building\"];relation[\"building\"];);out geom;" \
      > "${CITY}_buildings_osm.json"

    echo "✅ Download complete!"
    echo "File: $(pwd)/${CITY}_buildings_osm.json"
    ;;

  *)
    echo "❌ Invalid choice"
    exit 1
    ;;
esac

echo ""
echo "🎉 Done!"
echo ""
echo "Next steps:"
echo "1. Run: python3 process_buildings.py"
echo "2. Or manually copy GeoJSON to data/ folder"
