import requests
import json

# Bounding box around Himayat Sagar and Osman Sagar (Hyderabad/Rangareddy)
# Lon: 78.25 to 78.40, Lat: 17.30 to 17.42
bbox = "78.25,17.30,78.40,17.42"

url = "https://catalogue.dataspace.copernicus.eu/resto/api/collections/Sentinel2/search.json"
params = {
    "box": bbox,
    "productType": "S2MSI2A",
    "startDate": "2023-01-01T00:00:00Z",
    "completionDate": "2023-12-31T23:59:59Z",
    "maxRecords": 5,
    "cloudCover": "[0,10]",
    "sortParam": "startDate",
    "sortOrder": "descending"
}

print(f"Querying Copernicus Dataspace Catalogue for Sentinel-2 L2A imagery over {bbox} ...")
try:
    resp = requests.get(url, params=params, timeout=20)
    print("Status Code:", resp.status_code)
    if resp.status_code == 200:
        data = resp.json()
        features = data.get("features", [])
        print(f"Found {len(features)} matching low-cloud Sentinel-2 scenes:")
        for idx, f in enumerate(features):
            props = f.get("properties", {})
            title = props.get("title")
            dt = props.get("startDate")
            cloud = props.get("cloudCover")
            prod_id = f.get("id")
            print(f"  [{idx+1}] {title}")
            print(f"      Date: {dt}, Cloud Cover: {cloud}%, ID: {prod_id}")
            # quicklook
            quicklook = props.get("quicklook")
            print(f"      Quicklook URL: {quicklook}")
    else:
        print("Response text:", resp.text[:300])
except Exception as e:
    print("Error querying Copernicus:", e)
