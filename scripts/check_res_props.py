import json

with open('AquaPredict/data/raw/reservoir_locations.geojson', 'r', encoding='utf-8') as f:
    for line in f:
        if '"properties"' in line:
            print("Found line:", line[:400])
            break
