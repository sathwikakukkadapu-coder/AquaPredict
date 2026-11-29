import requests
import os

os.makedirs("AquaPredict/geospatial/satellite/raw", exist_ok=True)
os.makedirs("AquaPredict/geospatial/satellite/processed", exist_ok=True)

# May 03, 2023 product
p_may_id = "1bc0a598-e33c-4ed2-ae3b-24430dc9561c"
url_may = f"https://catalogue.dataspace.copernicus.eu/odata/v1/Products({p_may_id})/$value"

# Dec 09, 2023 product
p_dec_id = "9b8326c0-5087-4b17-8191-ed10ef29a229"
url_dec = f"https://catalogue.dataspace.copernicus.eu/odata/v1/Products({p_dec_id})/$value"

headers = {
    "User-Agent": "Mozilla/5.0"
}

print("Checking quicklook / image download for May 03, 2023...")
r = requests.get(url_may, headers=headers, timeout=15, stream=True)
print("May Quicklook Status:", r.status_code, "Content-Type:", r.headers.get("Content-Type"), "Content-Length:", r.headers.get("Content-Length"))

if r.status_code == 200:
    with open("AquaPredict/geospatial/satellite/raw/s2_may2023_quicklook.jpg", "wb") as f:
        f.write(r.content)
    print("Saved May 2023 quicklook to AquaPredict/geospatial/satellite/raw/s2_may2023_quicklook.jpg")

print("\nChecking quicklook / image download for Dec 09, 2023...")
r2 = requests.get(url_dec, headers=headers, timeout=15, stream=True)
print("Dec Quicklook Status:", r2.status_code, "Content-Type:", r2.headers.get("Content-Type"), "Content-Length:", r2.headers.get("Content-Length"))

if r2.status_code == 200:
    with open("AquaPredict/geospatial/satellite/raw/s2_dec2023_quicklook.jpg", "wb") as f:
        f.write(r2.content)
    print("Saved Dec 2023 quicklook to AquaPredict/geospatial/satellite/raw/s2_dec2023_quicklook.jpg")
