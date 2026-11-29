import requests
import json

base_url = "https://catalogue.dataspace.copernicus.eu/odata/v1/Products"

def get_scenes(start, end):
    point = "POINT(78.358 17.319)"
    filter_expr = f"Collection/Name eq 'SENTINEL-2' and contains(Name,'MSIL2A') and contains(Name,'T44QKE') and OData.CSC.Intersects(area=geography'SRID=4326;{point}') and ContentDate/Start gt {start} and ContentDate/Start lt {end}"
    url = f"{base_url}?$filter={filter_expr}&$top=5&$orderby=ContentDate/Start asc"
    r = requests.get(url, timeout=20)
    if r.status_code == 200:
        return r.json().get('value', [])
    return []

print("=== Pre-Monsoon (May 2023) ===")
pre = get_scenes("2023-05-01T00:00:00.000Z", "2023-05-31T23:59:59.000Z")
for s in pre:
    print(s.get('Id'), s.get('Name'), s.get('ContentDate', {}).get('Start'))

print("\n=== Post-Monsoon (December 2023) ===")
post = get_scenes("2023-12-01T00:00:00.000Z", "2023-12-31T23:59:59.000Z")
for s in post:
    print(s.get('Id'), s.get('Name'), s.get('ContentDate', {}).get('Start'))
