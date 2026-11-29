import requests

odata_url = "https://catalogue.dataspace.copernicus.eu/odata/v1/Products?$filter=Collection/Name%20eq%20'SENTINEL-2'%20and%20contains(Name,'MSIL2A')&$top=5"
print("Testing Copernicus OData endpoint...")
try:
    r = requests.get(odata_url, timeout=15)
    print("OData Status:", r.status_code)
    if r.status_code == 200:
        val = r.json().get('value', [])
        print(f"OData returned {len(val)} items:")
        for item in val:
            print(" -", item.get("Name"), "Date:", item.get("ContentDate", {}).get("Start"))
except Exception as e:
    print("OData error:", e)

# Also test STAC API: https://catalogue.dataspace.copernicus.eu/stac
stac_url = "https://catalogue.dataspace.copernicus.eu/stac/search"
print("\nTesting Copernicus STAC endpoint...")
try:
    payload = {
        "collections": ["SENTINEL-2"],
        "bbox": [78.25, 17.30, 78.40, 17.42],
        "limit": 3
    }
    r = requests.post(stac_url, json=payload, timeout=15)
    print("STAC Status:", r.status_code)
    if r.status_code == 200:
        val = r.json().get('features', [])
        print(f"STAC returned {len(val)} items:")
        for f in val:
            print(" -", f.get("id"), "Date:", f.get("properties", {}).get("datetime"))
except Exception as e:
    print("STAC error:", e)
