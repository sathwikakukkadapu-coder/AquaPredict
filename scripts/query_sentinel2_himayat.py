import requests
import json

# Himayat Sagar point: Lon 78.358, Lat 17.319
point = "POINT(78.358 17.319)"
query = f"https://catalogue.dataspace.copernicus.eu/odata/v1/Products?$filter=Collection/Name eq 'SENTINEL-2' and contains(Name,'MSIL2A') and OData.CSC.Intersects(area=geography'SRID=4326;{point}') and ContentDate/Start gt 2023-01-01T00:00:00.000Z and ContentDate/Start lt 2023-12-31T23:59:59.000Z&$top=10&$orderby=ContentDate/Start desc"

print("Querying Sentinel-2 L2A scenes over Himayat Sagar...")
r = requests.get(query, timeout=20)
print("Status:", r.status_code)
if r.status_code == 200:
    products = r.json().get('value', [])
    print(f"Found {len(products)} products:")
    for p in products[:5]:
        pid = p.get('Id')
        pname = p.get('Name')
        pdate = p.get('ContentDate', {}).get('Start')
        print(f"- ID: {pid} | Date: {pdate} | Name: {pname}")
        # Look at quicklook or nodes
        print(f"  Quicklook: https://catalogue.dataspace.copernicus.eu/odata/v1/Products({pid})/$value")
else:
    print("Error:", r.text[:300])
