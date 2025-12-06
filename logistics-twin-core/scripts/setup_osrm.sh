#!/bin/bash
# Script to download OSM data and pre-process for OSRM
#!/bin/bash
# File: logistics-twin-core/scripts/setup_osrm.sh

# Exit immediately if a command exits with a non-zero status
set -e

# Configuration
# REGION_URL="https://download.geofabrik.de/europe/monaco-latest.osm.pbf"
# FILE_NAME="monaco-latest.osm.pbf"
# MAP_NAME="monaco"

# Using Delaware, USA for a slightly more realistic test than Monaco, but still fast.
REGION_URL="https://download.geofabrik.de/north-america/us/delaware-latest.osm.pbf"
FILE_NAME="delaware-latest.osm.pbf"
MAP_NAME="delaware"

DATA_DIR="./infrastructure/data/osrm"

echo ">>> Setting up OSRM Data in $DATA_DIR"

# 1. Create directory if not exists
mkdir -p $DATA_DIR

# 2. Download Data
if [ ! -f "$DATA_DIR/$FILE_NAME" ]; then
    echo ">>> Downloading map data..."
    wget -O "$DATA_DIR/$FILE_NAME" "$REGION_URL"
else
    echo ">>> Map data already exists. Skipping download."
fi

# 3. Process Data using OSRM Docker (Extract, Partition, Customize)
# We use the car profile (mld algorithm) by default. 
# For logistics, we would eventually switch to 'truck' profile.

echo ">>> Extracting map data..."
docker run -t -v "${PWD}/$DATA_DIR:/data" osrm/osrm-backend osrm-extract -p /opt/car.lua /data/$FILE_NAME

echo ">>> Contracting map data (Switching to CH algorithm)..."
# This replaces osrm-partition and osrm-customize
docker run -t -v "${PWD}/$DATA_DIR:/data" osrm/osrm-backend osrm-contract /data/$FILE_NAME

echo ">>> OSRM Setup Complete."