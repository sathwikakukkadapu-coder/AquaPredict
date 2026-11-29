import requests
import zipfile
import os

url = "https://nwdp.nwic.gov.in/dataset/bbfedeba-9ea1-4b85-9b59-399bec4e93c3/resource/984945d8-4860-49c2-9f9b-a1b2648a7a84/download/dwa_ph2_ts_geojson.zip"
zip_path = "AquaPredict/data/raw/dwa_ph2_ts_geojson.zip"
extract_dir = "AquaPredict/geospatial/satellite/nwic_water_spread"
os.makedirs(extract_dir, exist_ok=True)

headers = {"User-Agent": "Mozilla/5.0"}
print(f"Downloading Satellite-Derived Water Spread Area for Telangana from {url}...")
r = requests.get(url, headers=headers, stream=True, timeout=60)
if r.status_code == 200:
    with open(zip_path, "wb") as f:
        for chunk in r.iter_content(chunk_size=1024*1024):
            if chunk:
                f.write(chunk)
    print(f"Saved {os.path.getsize(zip_path)/(1024*1024):.2f} MB. Extracting...")
    with zipfile.ZipFile(zip_path, 'r') as z:
        z.extractall(extract_dir)
        print("Extracted files:", z.namelist())
else:
    print(f"HTTP Status: {r.status_code}")
